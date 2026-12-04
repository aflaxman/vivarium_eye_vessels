"""The checker's own scoring of the saved networks of ONE test. Loads PyTorch: run it through v_queue.py only.

    octa/eval/venv/bin/python -I -B verify/code/v_score.py TEST  ->  verify/work/score_<TEST>.json   (numbers only)

Nothing of the builder's code is imported. Used: the harness (its loaders of the real parts and of a simulated set, its
network, its predict(), its metrics), behind the guards of the few-label stage (fd_guards.install(), so that a test part
cannot be loaded in this process). Thresholds are chosen by code of my own, Dice is computed by code of my own beside
the harness's.

For each of the nine networks of the test (three kinds of trees x three seeds) and for the saved networks of the
existing set of the same recipe:
  1. the threshold of reading 1 again (best mean primary score on the nine simulated validation pictures of its set,
     grid 0.05 to 0.95, the one nearest 0.5 within 0.002 of the best) and the scores of the real validation images at
     it, held against the record, image by image and score by score;
  2. the threshold of reading 2 again (real TRAINING part, wider grid) and its scores, held against the record;
  3. the primary score on the validation part at EVERY threshold of the wider grid (to see whether a difference lives
     in the choice of a threshold; no reading is made at a threshold chosen on the validation part);
  4. a reading at equal amount: the threshold at which the network marks, on the real TRAINING part, the share of
     pixels that the graders marked there;
  5. the highest output and the share of pixels at it (the ceiling);
  6. where the validation images hold the fovea (OCTA-500 3 mm, ROSE-1): the score restricted to the ring of 0.6 to
     1.4 mm about the fovea, to the disc inside it and to the rest, with the fovea taken (a) as the middle of the image
     and (b) as the darkest place of the smoothed picture near the middle (found on the validation picture itself).
No picture and no per-pixel array is written: the output holds scores, thresholds, counts and the estimated centres.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

os.environ.update({"OCTA_EVAL_THREADS": "1", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"})
sys.dont_write_bytecode = True
SCRATCH = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad")
STAGE = SCRATCH / "octa/macula/transfer_by_trees"
BUILD, OUT = STAGE / "build", STAGE / "verify" / "work"
sys.path.insert(0, str(SCRATCH / "octa/eval/few_dev/code"))
import fd_paths  # noqa: E402,F401  (puts the harness on the path)
import fd_guards as guards  # noqa: E402

guards.install()  # before anything can load a real picture in this process
import numpy as np  # noqa: E402
from scipy import ndimage as ndi  # noqa: E402

import datasets  # noqa: E402
import metrics  # noqa: E402
import models  # noqa: E402
import simset  # noqa: E402
import torch  # noqa: E402
import train  # noqa: E402

SET = {"octa500_3m": "g1lumen_units_inner", "giarratano": "g1_units_svc", "rose1_svc": "g1s_units_svc", "rose1_dvc": "g1_units_dvc"}
VAL = {"octa500_3m": [str(i) for i in range(10441, 10451)], "giarratano": [str(i) for i in range(22, 31)],
       "rose1_svc": [f"train_{i:02d}" for i in range(26, 31)], "rose1_dvc": [f"train_{i:02d}" for i in range(26, 31)]}
TRAIN = {"octa500_3m": [str(i) for i in range(10301, 10441)], "giarratano": [str(i) for i in range(1, 22)],
         "rose1_svc": [f"train_{i:02d}" for i in range(1, 26)], "rose1_dvc": [f"train_{i:02d}" for i in range(1, 26)]}
GRID = [round(0.05 * i, 2) for i in range(1, 20)]
WIDE = sorted(set(GRID) | {0.002, 0.005, 0.01, 0.02, 0.03, 0.04, 0.96, 0.97, 0.98, 0.99, 0.995, 0.998})
TIE = 0.002
PX_MM = 304.0 / 3.0  # pixels per mm of the 3 mm scans


def my_dice(pred: np.ndarray, label: np.ndarray) -> float:
    den = int(pred.sum()) + int(label.sum())
    return 2.0 * int((pred & label).sum()) / den if den else 1.0


def primary_of(pred: np.ndarray, s, mask_kind: bool) -> float:  # noqa: ANN001
    if s.valid is not None:
        pred = pred & s.valid
    if mask_kind:
        return my_dice(pred, s.target if s.valid is None else s.target & s.valid)
    centre = s.centre if s.valid is None else s.centre & s.valid
    return metrics.centreline_detection(metrics.skeleton(pred), centre)["cl_f1"]


def curve(probs: list, samples: list, mask_kind: bool, grid: list[float]) -> list[float]:
    return [float(np.mean([primary_of(p >= t, s, mask_kind) for p, s in zip(probs, samples)])) for t in grid]


def choose(scores: list[float], grid: list[float]) -> tuple[float, float]:
    top = max(scores)
    near = [(abs(t - 0.5), -t, t, s) for t, s in zip(grid, scores) if s >= top - TIE]
    _, _, t, s = min(near)
    return t, s


def rows_at(probs: list, samples: list, thr: float, deep: bool) -> list[dict]:
    return [{"sid": s.sid, **metrics.score(p >= thr, s.target, s.centre, s.valid, partial_label=deep)} for p, s in zip(probs, samples)]


def worst_difference(mine: list[dict], theirs: list[dict]) -> float:
    assert [r["sid"] for r in mine] == [r["sid"] for r in theirs]
    return max(abs(a[k] - b[k]) for a, b in zip(mine, theirs) for k in a if k != "sid")


def fovea_estimate(image: np.ndarray, valid: np.ndarray | None) -> tuple[float, float]:
    """(row, column) of the darkest place of the picture smoothed over 10 px, looked for within 45 px of the middle."""
    a = image.astype(float)
    if valid is not None:
        a = np.where(valid, a, a[valid].mean())
    smooth = ndi.gaussian_filter(a, 10.0, mode="nearest")
    h, w = a.shape
    cy, cx = (h - 1) / 2.0, (w - 1) / 2.0
    y0, y1, x0, x1 = int(cy - 45), int(cy + 46), int(cx - 45), int(cx + 46)
    window = smooth[y0:y1, x0:x1]
    iy, ix = np.unravel_index(int(np.argmin(window)), window.shape)
    return float(y0 + iy), float(x0 + ix)


def regions(shape: tuple, centre: tuple[float, float]) -> dict[str, np.ndarray]:
    yy, xx = np.indices(shape)
    r_mm = np.hypot(yy - centre[0], xx - centre[1]) / PX_MM
    return {"ring_0.6_to_1.4_mm": (r_mm >= 0.6) & (r_mm <= 1.4), "inside_0.6_mm": r_mm < 0.6, "outside_1.4_mm": r_mm > 1.4}


def restricted(pred: np.ndarray, s, region: np.ndarray, mask_kind: bool) -> dict:  # noqa: ANN001
    valid = np.ones(pred.shape, bool) if s.valid is None else s.valid
    pred = pred & valid
    if mask_kind:
        target = s.target & valid
        return {"score": my_dice(pred & region, target & region), "label_pixels": int((target & region).sum()), "label_pixels_all": int(target.sum()),
                "pred_pixels": int((pred & region).sum())}
    centre = s.centre & valid
    skel = metrics.skeleton(pred)
    sp, sl = skel & region, centre & region
    if not centre.any() or not skel.any():
        return {"score": None, "label_pixels": int(sl.sum()), "label_pixels_all": int(centre.sum()), "pred_pixels": int(sp.sum())}
    to_label, to_pred = ndi.distance_transform_edt(~centre), ndi.distance_transform_edt(~skel)
    precision = float((to_label[sp] <= 3.0).mean()) if sp.any() else None
    recall = float((to_pred[sl] <= 3.0).mean()) if sl.any() else None
    f1 = None if precision is None or recall is None else (2 * precision * recall / (precision + recall) if precision + recall > 0 else 0.0)
    return {"score": f1, "precision": precision, "recall": recall, "label_pixels": int(sl.sum()), "label_pixels_all": int(centre.sum()), "pred_pixels": int(sp.sum())}


def main() -> int:
    test = sys.argv[1]
    t_start = time.time()
    assert test in SET and torch.get_num_threads() == 1, (test, torch.get_num_threads())
    info = datasets.INFO[test]
    mask_kind, deep = info.label_kind == "mask", test == "rose1_dvc"
    real_val, real_train = guards.load_part(test, "val"), guards.load_part(test, "train")
    assert [s.sid for s in real_val] == VAL[test] and [s.sid for s in real_train] == TRAIN[test], "the loader did not give exactly the validation and the training part"
    train_label_fraction = float(np.mean([(s.target if s.valid is None else s.target & s.valid).sum() / (s.target.size if s.valid is None else s.valid.sum()) for s in real_train]))
    out: dict = {"test": test, "primary": "dice" if mask_kind else "cl_f1", "scored_ids": [s.sid for s in real_val], "n_threshold_part": len(real_train),
                 "real_training_part_label_fraction": train_label_fraction, "grid": GRID, "wide_grid": WIDE, "networks": {}}
    with_fovea = test in ("octa500_3m", "rose1_svc", "rose1_dvc")
    if with_fovea:
        centres = {s.sid: {"middle": ((s.image.shape[0] - 1) / 2.0, (s.image.shape[1] - 1) / 2.0), "darkest": fovea_estimate(s.image, s.valid)} for s in real_val}
        out["fovea_of_validation_images_row_col"] = centres
        out["image_shapes"] = sorted({str(s.image.shape) for s in real_val})
    names = sorted(p.stem for p in (BUILD / "runs").glob(f"*__{test}__unet__s*.json"))
    estimator_error = {}
    for name in names:
        rec = json.loads((BUILD / "runs" / f"{name}.json").read_text())
        weights = Path(rec["weights"]["file"])
        model = models.build("unet")
        model.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True))
        model = model.to(memory_format=torch.channels_last)  # as the network stood in the process that trained and scored it
        row: dict = {"weights": str(weights), "is_reference": name.startswith("reference__")}
        folder = Path(rec["sim_folder"]) if rec.get("sim_folder") else None
        if folder is not None and folder.exists():
            sim_val, warnings = simset.load(folder, info, "val")
            row["sim_validation_pictures"] = [s.sid for s in sim_val]
            probs_sim = train.predict(model, sim_val)
            thr1, select1 = choose(curve(probs_sim, sim_val, mask_kind, GRID), GRID)
            row.update(threshold_1_mine=thr1, select_score_1_mine=select1, threshold_1_record=rec["threshold"], select_score_1_record=rec["select_score"])
            if with_fovea and not row["is_reference"] and name.endswith("s0"):
                estimator_error[name] = [list(np.subtract(fovea_estimate(s.image, None), ((s.image.shape[0] - 1) / 2.0, (s.image.shape[1] - 1) / 2.0))) for s in sim_val]
        else:
            thr1 = rec["threshold"]
            row.update(threshold_1_mine=None, threshold_1_record=thr1, note="the set of this network is not at the folder its record names; its record's threshold is used")
        probs_val, probs_train = train.predict(model, real_val), train.predict(model, real_train)
        rows1 = rows_at(probs_val, real_val, thr1, deep)
        row["largest_difference_to_the_record_reading_1"] = worst_difference(rows1, rec["per_image"]) if thr1 == rec["threshold"] else None
        train_curve = curve(probs_train, real_train, mask_kind, WIDE)
        thr2, select2 = choose(train_curve, WIDE)
        rows2 = rows_at(probs_val, real_val, thr2, deep)
        row.update(threshold_2_mine=thr2, select_score_2_mine=select2, threshold_2_record=rec["reading_2"]["threshold"], select_score_2_record=rec["reading_2"]["select_score"])
        row["largest_difference_to_the_record_reading_2"] = worst_difference(rows2, rec["reading_2"]["per_image"]) if thr2 == rec["reading_2"]["threshold"] else None
        key = out["primary"]
        row["primary_1"] = float(np.mean([r[key] for r in rows1]))
        row["primary_2"] = float(np.mean([r[key] for r in rows2]))
        row["my_dice_against_the_harness_dice"] = max(abs(primary_of(p >= thr1, s, True) - r["dice"]) for p, s, r in zip(probs_val, real_val, rows1))
        # 3. every threshold, on the validation part (no reading is chosen there)
        val_curve = curve(probs_val, real_val, mask_kind, WIDE)
        row["validation_curve"] = val_curve
        row["best_on_validation"] = {"threshold": WIDE[int(np.argmax(val_curve))], "score": float(max(val_curve))}
        row["training_part_curve"] = train_curve
        # 4. equal amount: the threshold at which the share marked on the real training part is nearest the graders' share there
        valid_of = lambda s: np.ones(s.image.shape, bool) if s.valid is None else s.valid  # noqa: E731
        marked = [float(np.mean([(p[valid_of(s)] >= t).mean() for p, s in zip(probs_train, real_train)])) for t in WIDE]
        k = int(np.argmin([abs(m - train_label_fraction) for m in marked]))
        rows_m = rows_at(probs_val, real_val, WIDE[k], deep)
        row["equal_amount"] = {"threshold": WIDE[k], "marked_on_training_part": marked[k], "score": float(np.mean([r[key] for r in rows_m])), "per_image": [r[key] for r in rows_m],
                               "pred_fraction_on_validation": float(np.mean([r["pred_fraction"] for r in rows_m]))}
        # 5. ceiling
        tops = [float(p[valid_of(s)].max()) for p, s in zip(probs_val, real_val)]
        top = max(tops)
        row["highest_output"] = top
        row["share_of_pixels_at_the_highest_output"] = float(np.mean([(p[valid_of(s)] >= top - 1e-6).mean() for p, s in zip(probs_val, real_val)]))
        row["highest_output_record"] = rec["output_check"]["highest_output"]
        # 6. the ring
        if with_fovea:
            ring: dict = {}
            for which in ("middle", "darkest"):
                for reading, thr in (("reading_1", thr1), ("reading_2", thr2)):
                    per_region: dict = {}
                    for p, s in zip(probs_val, real_val):
                        for region_name, region in regions(s.image.shape, centres[s.sid][which]).items():
                            per_region.setdefault(region_name, []).append(restricted(p >= thr, s, region, mask_kind))
                    ring[f"{which}__{reading}"] = {
                        region_name: {"per_image": [r["score"] for r in rs], "mean": (float(np.mean([r["score"] for r in rs if r["score"] is not None])) if any(r["score"] is not None for r in rs) else None),
                                      "images_with_a_score": int(sum(r["score"] is not None for r in rs)), "label_pixels": [r["label_pixels"] for r in rs],
                                      "label_pixels_all": [r["label_pixels_all"] for r in rs], "pred_pixels": [r["pred_pixels"] for r in rs],
                                      **({"precision": [r.get("precision") for r in rs], "recall": [r.get("recall") for r in rs]} if not mask_kind else {})}
                        for region_name, rs in per_region.items()}
            row["regions"] = ring
        out["networks"][name] = row
        print(time.strftime("%H:%M:%S", time.gmtime()), name, f"thr1 {thr1} (record {rec['threshold']}), thr2 {thr2} (record {rec['reading_2']['threshold']}), {key} {row['primary_1']:.4f} / {row['primary_2']:.4f}, "
              f"largest difference to the record {row['largest_difference_to_the_record_reading_1']} / {row['largest_difference_to_the_record_reading_2']}", flush=True)
    if estimator_error:
        out["fovea_estimator_on_simulated_validation_pictures_offset_px"] = estimator_error
    out["seconds"] = round(time.time() - t_start, 1)
    out["torch"] = torch.__version__
    tmp = OUT / f"score_{test}.tmp"
    tmp.write_text(json.dumps(out, indent=1))
    tmp.replace(OUT / f"score_{test}.json")
    print(time.strftime("%H:%M:%S", time.gmtime()), f"{test}: {len(names)} networks scored again in {out['seconds']} s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

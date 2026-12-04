"""Tasks 1 and 2: every network of the report applied again from its weights file, with my own readers and scores.

    eval/venv/bin/python -I v4_rescore.py [--only PATTERN] [--redo]     -> out/v4/<record>.json, out/v4/hist__<record>.npz

Records: every development record of a tag r2_*, of the bar (earlier simulator, its stroke-label set, null set; every
seed) and of the pilot's units sets: the 82 networks of the report. No training. Development parts only (mylib has no
path to a test part). ROSE images are read; what is written of them is numbers per image and histograms of a network's
output over the pixels of an image (no positions).

Per network:
  set            training and validation names of its folder; the share of pixels of its training target (my reader)
  own_val        on the set's own validation pictures: the threshold chosen again by the protocol's rule and its score
                 (against the record), what the network marks there at the record's threshold and what its label marks
  own_train      (round 2 sets) the same two shares on the pictures it was trained on
  reproduce      every score of every image of the record made again at the record's threshold, with the network in the
                 memory format in which the harness scored it (channels last): the largest difference per score, and the
                 number of images that agree in every score to 1e-12
  mask labels:   graders   the ONE threshold at which the network marks on average over the development images what the
                           graders mark: exactly (the k-th largest output of the pooled pixels) and at the nearest edge of
                           a grid of 0.02 in logits (the colleague's way); Dice per image, and at the exact threshold the
                           centre-line scores
                 best      the single threshold with the best mean Dice (a grid of 0.01 in logits)
                 hist      per image the histogram of the output in logits (bins of 0.01) over the valid pixels and over
                           the labelled ones: Dice and marked fraction at any threshold follow (v6_effects.py)
  ROSE-1 deep:   sweep     every score at thresholds below, on and beyond the harness's grid; the largest output; the
                           threshold at which it marks what the graders' grown lines mark
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mylib as L  # noqa: E402

OUT = L.OUT / "v4"
PATTERNS = ["dev__sim__r2_*__unet__s*.json", "dev__sim__kreitner__*__unet__s*.json", "dev__sim__kreitnerstroke__*__unet__s*.json",
            "dev__sim__nullcurves__*__unet__s*.json", "dev__sim__pilot_units_*__unet__s*.json"]
EDGES = np.round(np.arange(-30.0, 30.0 + 1e-9, 0.01), 2)  # bin edges of the histograms, logits
COARSE = np.round(np.arange(-20.0, 20.0 + 1e-9, 0.02), 2)  # the colleague's grid
BELOW = [0.001, 0.005, 0.01, 0.02]
BEYOND = [0.96, 0.97, 0.98, 0.99, 0.995, 0.998, 0.999, 0.9995, 0.9999]
MASK_KEYS = ["dice", "pred_fraction", "label_fraction", "cldice", "cl_tprec", "cl_tsens", "cl_precision", "cl_recall", "cl_f1", "cl_f1_t1", "cl_precision_t1", "cl_recall_t1"]


def hists(zs, pics):
    nb = len(EDGES) + 1
    ha = np.zeros((len(pics), nb), np.uint32)
    hl = np.zeros((len(pics), nb), np.uint32)
    for i, (z, p) in enumerate(zip(zs, pics)):
        ha[i] = np.bincount(np.searchsorted(EDGES, z[p.valid], side="right"), minlength=nb)  # bin j: EDGES[j-1] <= z < EDGES[j]
        hl[i] = np.bincount(np.searchsorted(EDGES, z[p.target & p.valid], side="right"), minlength=nb)
    return ha, hl


def curves(ha, hl, n_valid, n_label):
    """[image, j]: Dice and marked fraction when every pixel with an output >= EDGES[j] is marked."""
    marked = np.cumsum(ha[:, ::-1].astype(np.int64), axis=1)[:, ::-1][:, 1:].astype(float)
    hit = np.cumsum(hl[:, ::-1].astype(np.int64), axis=1)[:, ::-1][:, 1:].astype(float)
    den = marked + n_label[:, None]
    dice = np.where(den > 0, 2.0 * hit / np.maximum(den, 1.0), 1.0)
    return dice, marked / n_valid[:, None]


def own_pictures(model, folder: Path, policy: str, primary: str, rec: dict, with_train: bool) -> dict:
    thr = rec["threshold"]
    tr, va = L.sim_split(folder)
    out: dict = {"n_train": len(tr), "n_val": len(va), "validation_names": va}
    pics = L.sim_pics(folder, policy, va)
    zs = [L.logit_map(model, p) for p in pics]
    probs = [L.prob_of(z) for z in zs]
    t, s, grid = L.pick_threshold(probs, pics, primary)
    out["threshold_mine"], out["score_mine"], out["threshold_record"], out["score_record"] = t, s, thr, rec["select_score"]
    out["scores_over_the_grid"] = grid
    rows = []
    for p, pic in zip(probs, pics):
        pred = p >= thr
        r = {"marks": float(pred.mean()), "label": float(pic.target.mean()), "dice": L.dice_of(pred, pic.target)}
        if primary == "cl_f1":
            r["cl_f1"] = L.line_match(L.thin(pred), pic.centre, 3.0)[2]
        rows.append(r)
    out["val"] = {k: float(np.mean([r[k] for r in rows])) for k in rows[0]}
    out["val_per_picture"] = rows
    out["largest_output_on_val"] = float(max(p.max() for p in probs))
    if with_train:
        pics = L.sim_pics(folder, policy, tr)
        rows = []
        for pic in pics:
            pred = L.prob_of(L.logit_map(model, pic)) >= thr
            rows.append({"marks": float(pred.mean()), "label": float(pic.target.mean()), "dice": L.dice_of(pred, pic.target)})
        out["train"] = {k: float(np.mean([r[k] for r in rows])) for k in rows[0]}
        out["label_fraction_train_mine"] = out["train"]["label"]
    return out


def reproduce(rec: dict, preds: list, dev: list, deep: bool) -> tuple[dict, list]:
    by = {r["sid"]: r for r in rec["per_image"]}
    rows = [L.all_scores(pr, pic, deep=deep) for pr, pic in zip(preds, dev)]
    keys = [k for k in rec["per_image"][0] if k != "sid"]
    diff = {k: float(max(abs(r[k] - by[pic.sid][k]) for r, pic in zip(rows, dev))) for k in keys}
    same = sum(1 for r, pic in zip(rows, dev) if all(abs(r[k] - by[pic.sid][k]) <= 1e-12 for k in keys))
    return {"largest_difference_per_score": diff, "largest_difference": max(diff.values()), "images_identical_in_every_score": same, "images": len(dev),
            "mean_primary_mine": float(np.mean([r[rec["primary"]] for r in rows])), "mean_primary_record": rec["summary"][rec["primary"]]["mean"]}, rows


def one(rec: dict, dev: list) -> dict:
    test, tag = rec["test_set"], rec["sim_tag"]
    primary = L.PRIMARY[test]
    deep = test == "rose1_dvc"
    folder = Path(rec["sim_folder"])
    weights = L.WEIGHTS / f"{tag}__{test}__unet__s{rec['seed']}.pt"
    model = L.net(weights)
    thr = rec["threshold"]
    doc: dict = {"record": rec["name"], "tag": tag, "test": test, "seed": rec["seed"], "threshold": thr, "primary": primary, "weights": weights.name}
    doc["own"] = own_pictures(model, folder, L.POLICY[test], primary, rec, with_train=tag.startswith("r2_"))
    zs = [L.logit_map(model, p) for p in dev]
    probs = [L.prob_of(z) for z in zs]
    doc["reproduce"], rows_own = reproduce(rec, [p >= thr for p in probs], dev, deep)
    is_val = np.array([p.part == "val" for p in dev])
    n_valid = np.array([float(p.valid.sum()) for p in dev])
    n_label = np.array([float((p.target & p.valid).sum()) for p in dev])
    lab_frac = float((n_label / n_valid).mean())
    doc["graders_mark"] = lab_frac
    doc["graders_mark_validation_part"] = float((n_label / n_valid)[is_val].mean())
    doc["marks_real_own"] = float(np.mean([r["pred_fraction"] for r in rows_own]))
    doc["largest_output_on_real"] = float(max(float(p[pic.valid].max()) for p, pic in zip(probs, dev)))
    doc["sids"] = [p.sid for p in dev]
    doc["parts"] = [p.part for p in dev]
    doc["own_primary_per_image"] = [r[primary] for r in rows_own]
    doc["own_pred_fraction_per_image"] = [r["pred_fraction"] for r in rows_own]

    # the threshold at which the network marks, on average over the images, exactly what the graders mark
    assert len(set(n_valid.tolist())) == 1  # every image of a test has the same number of valid pixels, so the mean fraction is the pooled one
    pooled = np.concatenate([z[p.valid] for z, p in zip(zs, dev)])
    k = int(round(lab_frac * pooled.size))
    z_g = float(np.partition(pooled, pooled.size - k)[pooled.size - k])  # the k-th largest output
    del pooled
    rows_g = [L.all_scores(z >= z_g, pic, deep=deep) for z, pic in zip(zs, dev)]
    g = {"logit": z_g, "threshold": L.to_prob(z_g), "fraction": float(np.mean([r["pred_fraction"] for r in rows_g]))}
    for key in rows_g[0]:
        g[key] = float(np.nanmean([r[key] for r in rows_g]))
    g["primary_per_image"] = [r[primary] for r in rows_g]
    g["primary_validation_part"] = float(np.mean(np.array(g["primary_per_image"])[is_val]))
    doc["graders_exact"] = g

    ha, hl = hists(zs, dev)
    if not deep:
        dice, frac = curves(ha, hl, n_valid, n_label)
        mfrac = frac.mean(axis=0)
        # the colleague's way: the nearest edge of a grid of 0.02 in logits
        idx = np.array([int(np.argmin(np.abs(EDGES - c))) for c in COARSE])
        jc = idx[int(np.argmin(np.abs(mfrac[idx] - lab_frac)))]
        doc["graders_grid002"] = {"logit": float(EDGES[jc]), "threshold": L.to_prob(float(EDGES[jc])), "fraction": float(mfrac[jc]), "dice": float(dice[:, jc].mean()),
                                  "dice_validation_part": float(dice[is_val, jc].mean()), "dice_per_image": dice[:, jc].tolist()}
        jb_c = idx[int(np.argmax(dice[:, idx].mean(axis=0)))]
        doc["best_grid002"] = {"logit": float(EDGES[jb_c]), "threshold": L.to_prob(float(EDGES[jb_c])), "fraction": float(mfrac[jb_c]), "dice": float(dice[:, jb_c].mean()),
                               "dice_per_image": dice[:, jb_c].tolist()}
        jb = int(np.argmax(dice.mean(axis=0)))
        doc["best"] = {"logit": float(EDGES[jb]), "threshold": L.to_prob(float(EDGES[jb])), "fraction": float(mfrac[jb]), "dice": float(dice[:, jb].mean()),
                       "dice_per_image": dice[:, jb].tolist()}
        # the histogram against the marks themselves, at the record's threshold where it falls on an edge
        j_own = int(np.argmin(np.abs(EDGES - L.to_logit(thr))))
        doc["histogram_check"] = {"edge": float(EDGES[j_own]), "logit_of_threshold": L.to_logit(thr), "dice_from_histogram": float(dice[:, j_own].mean()),
                                  "dice_from_marks": doc["reproduce"]["mean_primary_mine"]}
        lab = hl.sum(axis=0).astype(float)
        upper = np.concatenate([EDGES, [np.inf]])
        doc["label_pixels_with_output_under"] = {str(q): float(lab[upper <= L.to_logit(q) + 1e-9].sum() / lab.sum()) for q in (0.01, 0.05, 0.5)}
    else:
        def at(t: float) -> dict:
            rr = [L.all_scores(p >= t, pic, deep=True) for p, pic in zip(probs, dev)]
            o = {key: float(np.nanmean([r[key] for r in rr])) for key in rr[0]}
            o["threshold"] = t
            o["cl_f1_validation_part"] = float(np.mean(np.array([r["cl_f1"] for r in rr])[is_val]))
            o["zone_precision_inside"] = float(np.mean([r["zone_cl_precision"] for r in rr]))
            return o
        doc["sweep"] = [at(t) for t in BELOW + L.GRID + BEYOND]
        doc["best_tried"] = max(doc["sweep"], key=lambda r: r["cl_f1"])
        doc["best_of_the_grid"] = max((r for r in doc["sweep"] if r["threshold"] in L.GRID), key=lambda r: r["cl_f1"])
        doc["own_rows_mean"] = {key: float(np.nanmean([r[key] for r in rows_own])) for key in rows_own[0]}
        doc["own_cl_f1_validation_part"] = float(np.mean(np.array([r["cl_f1"] for r in rows_own])[is_val]))
        doc["own_share_of_marks_in_zone_exact"] = float(np.nanmean([r["share_of_marks_in_zone"] for r in rows_own]))
        v = [r["zone_pred_fraction"] * r["zone_fraction"] / r["pred_fraction"] for r in rows_own if r["pred_fraction"] > 0]
        doc["own_share_of_marks_in_zone_colleagues_formula"] = float(np.mean(v)) if v else None
    np.savez_compressed(OUT / f"hist__{rec['name']}.npz", edges=EDGES, hist_all=ha, hist_lab=hl, sids=np.array(doc["sids"]), parts=np.array(doc["parts"]),
                        n_valid=n_valid, n_label=n_label)
    return doc


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="*")
    ap.add_argument("--redo", action="store_true")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    seen: dict = {}
    for pat in PATTERNS:
        for p in sorted(L.RUNS_DEV.glob(pat)):
            if fnmatch.fnmatch(p.stem, args.only):
                seen[p.name] = p
    recs = [json.loads(seen[k].read_text()) for k in sorted(seen)]
    print(f"{len(recs)} records", flush=True)
    for test in ("octa500_3m", "rose1_svc", "giarratano", "rose1_dvc"):
        mine = [r for r in recs if r["test_set"] == test and (args.redo or not (OUT / f"{r['name']}.json").exists())]
        if not mine:
            continue
        dev = L.real_dev(test)
        for rec in mine:
            t0 = time.perf_counter()
            doc = one(rec, dev)
            doc["time_s"] = time.perf_counter() - t0
            doc["written_utc"] = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())
            tmp = OUT / f"{rec['name']}.tmp"
            tmp.write_text(json.dumps(doc))
            tmp.replace(OUT / f"{rec['name']}.json")
            rp, ow = doc["reproduce"], doc["own"]
            print(f"{time.strftime('%H:%M:%S', time.gmtime())} {rec['name']}: threshold mine {ow['threshold_mine']} record {ow['threshold_record']} (score {ow['score_mine']:.6f} / {ow['score_record']:.6f}); "
                  f"record made again to {rp['largest_difference']:.1e}, {rp['images_identical_in_every_score']} of {rp['images']} identical; marks real {doc['marks_real_own']:.4f} "
                  f"own val {ow['val']['marks']:.4f} (label {ow['val']['label']:.4f})" + (f" own train {ow['train']['marks']:.4f} (label {ow['train']['label']:.4f})" if "train" in ow else "")
                  + f"; graders' fraction: {doc['graders_exact'][doc['primary']]:.4f} at {doc['graders_exact']['threshold']:.4f} ({doc['time_s']:.0f} s)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

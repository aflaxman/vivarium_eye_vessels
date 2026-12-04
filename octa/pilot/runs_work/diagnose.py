"""What a network trained on simulated pictures marks and misses on the real DEVELOPMENT images.

    python -I diagnose.py [--only TAG,TAG] [--redo]

For every development-mode record of a pilot set (eval/runs_dev/dev__sim__pilot_*) and, for
orientation, for the bar's U-Nets of seed 0 (earlier simulator, its stroke-label variant on
OCTA-500, null set): the saved network (eval/weights/, trained on simulated pictures alone) is
loaded and applied to the real training and validation parts again. No training, no test part.

Per network, in diagnose/<record>.json (numbers only; ROSE pictures are read, nothing of them is
written):
  reproduce     largest difference between the scores made here and the scores of the record
  sweep         mean primary score on the development part at every threshold of the harness's
                grid, and the best of them ("oracle": it uses the real labels, so it is a
                diagnosis of the operating point, never a row of a table)
  break_even    Dice when the network marks exactly as many pixels as the label of each image
                (its most probable pixels): the score with the label policy's DENSITY taken out
  ceiling       2 min(p, l) / (p + l): the Dice that the predicted and labelled fractions of each
                image allow at best
  marks         where the marks lie: centre lines with no labelled line within 3 px ("marked, not
                labelled") and labelled lines with no mark within 3 px ("labelled, missed"), their
                grey values, whether the extra marks hang on labelled vessels, how much of the
                surplus is a wider stroke on a labelled vessel and how much is another vessel
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
CODE = OCTA / "eval" / "code"
WORK = OCTA / "pilot" / "runs_work"
OUT = WORK / "diagnose"
BAR = [("kreitner", t) for t in ("octa500_3m", "rose1_svc", "giarratano", "rose1_dvc")] + [("nullcurves", t) for t in ("octa500_3m", "rose1_svc", "giarratano", "rose1_dvc")] \
    + [("kreitnerstroke", "octa500_3m")]

sys.path.insert(0, str(CODE))
import numpy as np  # noqa: E402
from scipy import ndimage as ndi  # noqa: E402

import datasets  # noqa: E402
import experiments as ex  # noqa: E402
import metrics  # noqa: E402
import models  # noqa: E402
import paths  # noqa: E402
import train  # noqa: E402

EIGHT = np.ones((3, 3), bool)
ZONE_DISC_PX = 15.0


def mean_of(rows: list[dict], key: str) -> float | None:
    v = np.array([r[key] for r in rows if r.get(key) is not None and not np.isnan(r[key])], float)
    return float(v.mean()) if len(v) else None


def summarise(rows: list[dict]) -> dict:
    keys = sorted({k for r in rows for k, v in r.items() if isinstance(v, float)})
    out = {}
    for k in keys:
        v = np.array([r[k] for r in rows if isinstance(r.get(k), float) and not np.isnan(r[k])], float)
        if len(v):
            out[k] = {"mean": float(v.mean()), "sd": float(v.std(ddof=1)) if len(v) > 1 else 0.0, "n": int(len(v))}
    return out


def valid_of(s) -> np.ndarray:
    return np.ones(s.image.shape, bool) if s.valid is None else s.valid


def zscore(s) -> np.ndarray:
    v = valid_of(s)
    return (s.image - s.image[v].mean()) / (s.image[v].std() + 1e-6)


def break_even(prob: np.ndarray, s) -> float:
    """Dice of the k most probable valid pixels against the label, k = the number of labelled valid pixels."""
    v = valid_of(s)
    target = s.target & v
    k = int(np.count_nonzero(target))
    if k == 0:
        return float("nan")
    p = np.where(v, prob, -1.0).ravel()
    idx = np.argpartition(-p, k - 1)[:k]
    pred = np.zeros(p.shape, bool)
    pred[idx] = True
    return metrics.dice(pred.reshape(prob.shape), target)


def m(a: np.ndarray, where: np.ndarray) -> float:
    return float(a[where].mean()) if where.any() else float("nan")


def share(a: np.ndarray, b: np.ndarray) -> float:
    n = np.count_nonzero(a)
    return float(np.count_nonzero(a & b) / n) if n else float("nan")


def marks(prob: np.ndarray, thr: float, s, thick: np.ndarray | None = None, test: str = "") -> dict:
    v = valid_of(s)
    pred = (prob >= thr) & v
    label = s.target & v
    z = zscore(s)
    sk_p = metrics.skeleton(pred)
    sk_l = (s.centre & v) if s.centre is not None else metrics.skeleton(label)
    d_l = ndi.distance_transform_edt(~sk_l) if sk_l.any() else np.full(pred.shape, 1e9)
    d_p = ndi.distance_transform_edt(~sk_p) if sk_p.any() else np.full(pred.shape, 1e9)
    far_p, near_p = sk_p & (d_l > 3.0), sk_p & (d_l <= 3.0)
    missed_l, found_l = sk_l & (d_p > 3.0), sk_l & (d_p <= 3.0)
    comp, _ = ndi.label(pred, structure=EIGHT)
    attached = np.unique(comp[near_p])
    attached = attached[attached > 0]
    far_attached = np.isin(comp, attached) & far_p
    fp, fn = pred & ~label, label & ~pred
    near_label = ndi.binary_dilation(label, structure=EIGHT, iterations=2)
    near_pred = ndi.binary_dilation(pred, structure=EIGHT, iterations=2)
    w_pred = 2.0 * ndi.distance_transform_edt(pred)
    w_label = 2.0 * ndi.distance_transform_edt(label)
    n_pred, n_label = max(1, np.count_nonzero(pred)), max(1, np.count_nonzero(label))
    out = {
        "marked_not_labelled_line_share": float(np.count_nonzero(far_p) / max(1, np.count_nonzero(sk_p))),
        "labelled_missed_line_share": float(np.count_nonzero(missed_l) / max(1, np.count_nonzero(sk_l))),
        "extra_lines_hanging_on_labelled_vessels": float(np.count_nonzero(far_attached) / max(1, np.count_nonzero(far_p))) if far_p.any() else float("nan"),
        "grey_z_marked_and_labelled_line": m(z, near_p), "grey_z_marked_not_labelled_line": m(z, far_p),
        "grey_z_labelled_found_line": m(z, found_l), "grey_z_labelled_missed_line": m(z, missed_l),
        "grey_z_background": m(z, v & ~pred & ~label),
        "surplus_share_of_marks": float(np.count_nonzero(fp) / n_pred),  # marked pixels that the label does not hold
        "surplus_beside_a_label": share(fp, near_label),  # of them: within 2 px of the label (a wider stroke, or the next pixel of a line)
        "missing_share_of_label": float(np.count_nonzero(fn) / n_label),
        "missing_beside_a_mark": share(fn, near_pred),  # label pixels missed within 2 px of a mark (a narrower stroke); the rest are vessels not marked at all
        "width_px_of_marks_on_labelled_vessels": float(np.median(w_pred[near_p])) if near_p.any() else float("nan"),
        "width_px_of_the_label_there": float(np.median(w_label[found_l & label])) if (found_l & label).any() else float("nan"),
        "area_over_line_px_marks": float(np.count_nonzero(pred) / max(1, np.count_nonzero(sk_p))),
        "area_over_line_px_label": float(np.count_nonzero(label) / max(1, np.count_nonzero(sk_l))),
    }
    if thick is not None:  # ROSE-1 superficial: the pixel label of the wide vessels apart from the centre lines of the others
        thick = thick & v
        thin_only = sk_l & ~thick
        grown = ndi.binary_dilation(pred, structure=EIGHT)
        beside_thin = ndi.binary_dilation(thin_only, structure=EIGHT) & ~thick
        out.update({
            "thick_recall": share(thick, pred), "thin_only_line_recall_1px": share(thin_only, grown), "thin_only_line_recall_3px": share(thin_only, d_p <= 3.0),
            "marks_in_thick": share(pred, thick), "marks_on_thin_only_lines_1px": share(pred, beside_thin), "marks_elsewhere": share(pred, ~thick & ~beside_thin),
            "thick_share_of_label": float(np.count_nonzero(thick) / n_label),
        })
    if test == "rose1_dvc":
        zone = metrics.labelled_zone(sk_l, 3.0) & v
        out.update({
            "zone_share_of_image": float(np.count_nonzero(zone) / np.count_nonzero(v)), "marks_inside_zone": share(pred, zone),
            "marked_fraction_inside_zone": share(zone, pred), "marked_fraction_outside_zone": share(v & ~zone, pred),
            "labelled_fraction_inside_zone": share(zone, label),
        })
    if test == "giarratano":
        out["largest_free_disc_px"] = float(ndi.distance_transform_edt(np.pad(~label, 1, constant_values=False)).max())
    return out


def diagnose(rec: dict) -> dict:
    import torch

    tag, test, net, seed = rec["sim_tag"], rec["test_set"], rec["net"], rec["seed"]
    info = datasets.INFO[test]
    model = models.build(net)
    model.load_state_dict(torch.load(ex.weights_path(tag, test, net, seed), map_location="cpu", weights_only=True))
    samples = ex.dev_part(test)
    thr = rec["threshold"]
    probs = train.predict(model, samples)
    rows = train.evaluate(probs, samples, thr, info)
    primary = train.primary_key(info)
    by_sid = {r["sid"]: r for r in rec["per_image"]}
    diff = max(abs(r[k] - by_sid[r["sid"]][k]) for r in rows for k in ("dice", "pred_fraction", primary))
    val_ids = set(rec["dev_parts"]["val"])
    thick = {s.sid: s.target for part in ex.DEV_PARTS for s in datasets.load("rose1_svc_thick", part)} if test == "rose1_svc" else {}
    sweep = []
    for t in train.THRESHOLDS:
        vals = []
        for p, s in zip(probs, samples):
            pred = (p >= t) & valid_of(s)
            if info.label_kind == "mask":
                vals.append(metrics.dice(pred, s.target & valid_of(s)))
            else:
                vals.append(metrics.centreline_detection(metrics.skeleton(pred), s.centre & valid_of(s))["cl_f1"])
        sweep.append({"threshold": t, "mean": float(np.mean(vals)), "mean_validation_part": float(np.mean([x for x, s in zip(vals, samples) if s.sid in val_ids])),
                      "predicted_fraction": float(np.mean([((p >= t) & valid_of(s)).sum() / valid_of(s).sum() for p, s in zip(probs, samples)]))})
    best = max(sweep, key=lambda r: r["mean"])
    per_image = []
    for p, s, r in zip(probs, samples, rows):
        pf, lf = r["pred_fraction"], r["label_fraction"]
        row = {"sid": s.sid, "part": "val" if s.sid in val_ids else "train", primary: r[primary], "dice": r["dice"], "pred_fraction": pf, "label_fraction": lf,
               "break_even_dice": break_even(p, s), "ceiling_dice_of_the_fractions": float(2.0 * min(pf, lf) / (pf + lf)) if pf + lf > 0 else float("nan")}
        row.update(marks(p, thr, s, thick.get(s.sid), test))
        per_image.append(row)
    return {
        "record": rec["name"], "tag": tag, "test": test, "seed": seed, "threshold": thr, "primary": primary, "n": len(rows),
        "reproduce_max_abs_difference": float(diff), "mean_primary_here": float(np.mean([r[primary] for r in rows])), "mean_primary_record": rec["summary"][primary]["mean"],
        "sweep": sweep, "oracle_threshold": best["threshold"], "oracle_mean": best["mean"], "summary": summarise(per_image),
        "summary_validation_part": summarise([r for r in per_image if r["part"] == "val"]), "per_image": per_image, "written": time.strftime("%Y-%m-%d %H:%M:%S"),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", default="")
    ap.add_argument("--redo", action="store_true")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    recs = [json.loads(p.read_text()) for p in sorted(paths.RUNS_DEV.glob("dev__sim__pilot_*__unet__s*.json"))]
    for tag, test in BAR:
        p = paths.RUNS_DEV / f"dev__sim__{tag}__{test}__unet__s0.json"
        if p.exists():
            recs.append(json.loads(p.read_text()))
    only = [t for t in args.only.split(",") if t]
    for rec in recs:
        if only and rec["sim_tag"] not in only:
            continue
        path = OUT / f"{rec['name']}.json"
        if path.exists() and not args.redo:
            continue
        t0 = time.perf_counter()
        doc = diagnose(rec)
        path.write_text(json.dumps(doc, indent=1))
        s = doc["summary"]
        print(f"{rec['name']}: reproduces to {doc['reproduce_max_abs_difference']:.1e}; {doc['primary']} {doc['mean_primary_here']:.4f} at {doc['threshold']}, "
              f"oracle {doc['oracle_mean']:.4f} at {doc['oracle_threshold']}, break-even Dice {s['break_even_dice']['mean']:.4f}, "
              f"marked not labelled {s['marked_not_labelled_line_share']['mean']:.3f}, labelled missed {s['labelled_missed_line_share']['mean']:.3f} ({time.perf_counter() - t0:.0f} s)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Steps 1, 2 and 4, the part that needs the saved weights: every network of the pilot applied again, with own code.

    python -I v4_rescore.py [--tests octa500_3m,rose1_svc,giarratano,rose1_dvc] [--only TAG,TAG] [--bar-seeds 0,1,2] [--redo]

For every development record of a pilot set and for the bar's U-Nets of seed 0 (earlier simulator, its stroke-label
variant, null set): the weights file of the record is loaded and the network is applied with the readers, the
standardisation and the scores of vlib.py (own code; of the harness only the definition of the network).
No training. No test part (vlib has none). ROSE images are read; nothing of them is written: the outputs are
numbers per image and histograms of the network's output over the pixels of an image (no positions).

Per network, in out/v4/<record>.json:
  set_label_fraction   the share of pixels of the training target on the set's training pictures (own reading),
                       against the record's sim_label_fraction
  threshold            chosen again on the simulated validation pictures (the last tenth of the sorted names) by
                       the protocol's rule, against the record's threshold and score there
  reproduce            every score of every development image at the record's threshold, against the record
  sweep                mean primary score and mean marked fraction at every threshold of the grid, on the whole
                       development part and on the validation part; the best of the grid (uses real labels)
  break_even           Dice when the network marks, in each image, as many pixels as the label holds
  ceiling              2 min(p, l) / (p + l) per image
  marks                what is marked and not labelled, labelled and missed (section 8 of the report)
and in out/v4/hist__<record>.npz: per image the histogram of the network's output (in logits, bins of 0.02) over
all valid pixels and over the labelled ones, from which the Dice and the marked fraction at ANY threshold follow.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vlib  # noqa: E402

OUT = vlib.OUT / "v4"
EIGHT = np.ones((3, 3), bool)
EDGES = np.round(np.arange(-20.0, 20.0 + 1e-9, 0.02), 2)  # bin edges of the histograms, in logits
BAR = [("kreitner", "eval/simsets/kreitner2024"), ("nullcurves", "eval/simsets/null_curves"), ("kreitnerstroke", "eval/simsets/kreitner2024_strokes")]
SIM_KEYS = ["dice", "pred_fraction", "label_fraction", "cldice", "cl_precision", "cl_recall", "cl_f1", "cl_f1_t1", "cl_precision_t1", "cl_recall_t1"]
DEEP_KEYS = ["zone_cl_precision", "zone_cl_f1", "dice_rose_tol", "zone_fraction", "zone_pred_fraction"]


def logits(model, s: vlib.S) -> np.ndarray:
    import torch
    import torch.nn.functional as F

    v = s.image[s.valid]
    x = (s.image.astype(np.float32) - float(v.mean())) / (float(v.std()) + 1e-6)
    x = np.where(s.valid, x, 0.0).astype(np.float32)
    t = torch.from_numpy(x[None, None])
    h, w = t.shape[-2:]
    ph, pw = (-h) % 4, (-w) % 4
    if ph or pw:
        t = F.pad(t, (0, pw, 0, ph), mode="reflect")
    with torch.no_grad():
        y = model(t)[0, 0, :h, :w]
    return y.numpy().copy()


def sigmoid32(z: np.ndarray) -> np.ndarray:
    import torch

    return torch.sigmoid(torch.from_numpy(z)).numpy()


def share(a: np.ndarray, b: np.ndarray) -> float:
    n = np.count_nonzero(a)
    return float(np.count_nonzero(a & b) / n) if n else float("nan")


def mean_at(a: np.ndarray, where: np.ndarray) -> float:
    return float(a[where].mean()) if where.any() else float("nan")


def marks(pred: np.ndarray, s: vlib.S, test: str) -> dict:
    v = s.valid
    p, l = pred & v, s.target & v
    z = (s.image - s.image[v].mean()) / (s.image[v].std() + 1e-6)
    sp = vlib.skel(p)
    sl = (s.centre & v) if s.centre is not None else vlib.skel(l)
    near_l, near_p = vlib.within(sl, 3.0), vlib.within(sp, 3.0)
    far_line, near_line = sp & ~near_l, sp & near_l
    missed, found = sl & ~near_p, sl & near_p
    surplus, missing = p & ~l, l & ~p
    two = lambda m: ndi.binary_dilation(m, structure=EIGHT, iterations=2)  # noqa: E731  within 2 px (a square of 5 x 5)
    comp, _ = ndi.label(p, structure=EIGHT)
    hang = np.unique(comp[near_line])
    hang = hang[hang > 0]
    out = {
        "line_marked_not_labelled": float(np.count_nonzero(far_line) / max(1, np.count_nonzero(sp))),
        "line_labelled_missed": float(np.count_nonzero(missed) / max(1, np.count_nonzero(sl))),
        "surplus_share_of_marks": float(np.count_nonzero(surplus) / max(1, np.count_nonzero(p))),
        "surplus_within_2px_of_label": share(surplus, two(l)),
        "surplus_within_2px_of_label_disc": share(surplus, vlib.within(l, 2.0)),
        "missing_share_of_label": float(np.count_nonzero(missing) / max(1, np.count_nonzero(l))),
        "missing_within_2px_of_mark": share(missing, two(p)),
        "extra_lines_hanging": share(far_line, np.isin(comp, hang)),
        "grey_line_marked_and_labelled": mean_at(z, near_line), "grey_line_marked_not_labelled": mean_at(z, far_line),
        "grey_line_labelled_found": mean_at(z, found), "grey_line_labelled_missed": mean_at(z, missed), "grey_background": mean_at(z, v & ~p & ~l),
    }
    if s.thick is not None:
        thick = s.thick & v
        thin_only = sl & ~thick
        beside_thin = ndi.binary_dilation(thin_only, structure=EIGHT) & ~thick
        out.update({"thick_found": share(thick, p), "thin_only_found_1px": share(thin_only, ndi.binary_dilation(p, structure=EIGHT)),
                    "marks_in_thick": share(p, thick), "marks_on_thin_only": share(p, beside_thin), "marks_elsewhere": share(p, ~thick & ~beside_thin)})
    if test == "rose1_dvc":
        from skimage.morphology import convex_hull_image

        zone = (vlib.within(convex_hull_image(sl), 3.0) if sl.any() else np.zeros(sl.shape, bool)) & v
        out.update({"zone_share": float(np.count_nonzero(zone) / np.count_nonzero(v)), "marks_inside_zone": share(p, zone), "marked_inside_zone": share(zone, p),
                    "marked_outside_zone": share(v & ~zone, p), "labelled_inside_zone": share(zone, l)})
    return out


def nanmean(rows: list[dict], key: str) -> float | None:
    v = np.array([r[key] for r in rows if key in r and r[key] is not None and not np.isnan(r[key])], float)
    return float(v.mean()) if len(v) else None


def one(rec: dict, folder: Path, weights: Path, dev: list[vlib.S]) -> dict:
    test, prim = rec["test_set"], vlib.PRIMARY[rec["test_set"]]
    policy = vlib.POLICY[test]
    deep = test == "rose1_dvc"
    model = vlib.net(weights)
    thr = rec["threshold"]
    doc: dict = {"record": rec["name"], "tag": rec["sim_tag"], "test": test, "seed": rec["seed"], "threshold_of_the_record": thr, "primary": prim}

    # what the set's training target marks, and the threshold from its validation pictures
    train_ids, val_ids = vlib.sim_split(folder)
    tr = vlib.sim_samples(folder, policy, train_ids)
    doc["set_label_fraction"] = {"mine": float(np.mean([s.target.mean() for s in tr])), "record": rec["sim_label_fraction"], "n_train": len(tr), "n_val": len(val_ids)}
    del tr
    val = vlib.sim_samples(folder, policy, val_ids)
    probs_val = [sigmoid32(logits(model, s)) for s in val]
    t_mine, score_mine, grid_scores = vlib.choose_threshold(probs_val, val, prim)
    doc["threshold"] = {"mine": t_mine, "record": thr, "score_mine": score_mine, "score_record": rec["select_score"], "same": t_mine == thr,
                        "score_difference": score_mine - rec["select_score"], "validation_pictures": val_ids, "scores_over_the_grid": grid_scores}
    doc["on_its_own_validation_pictures"] = {k: float(np.mean([vlib.scores(p >= thr, s, deep)[k] for p, s in zip(probs_val, val)])) for k in ("dice", "pred_fraction", "label_fraction", "cl_f1", "cl_precision", "cl_recall")}

    # the real development part
    zs = [logits(model, s) for s in dev]
    probs = [sigmoid32(z) for z in zs]
    by_sid = {r["sid"]: r for r in rec["per_image"]}
    rows, per_image = [], []
    keys = SIM_KEYS + (DEEP_KEYS if deep else [])
    for p, s in zip(probs, dev):
        r = vlib.scores(p >= thr, s, deep)
        rows.append(r)
    doc["reproduce"] = {k: float(max(abs(r[k] - by_sid[s.sid][k]) for r, s in zip(rows, dev))) for k in keys}
    doc["reproduce"]["largest"] = max(doc["reproduce"].values())
    doc["reproduce"]["primary_mean_mine"] = float(np.mean([r[prim] for r in rows]))
    doc["reproduce"]["primary_mean_record"] = rec["summary"][prim]["mean"]

    sweep = []
    for t in vlib.GRID:
        vals, fr = [], []
        for p, s in zip(probs, dev):
            pred = (p >= t) & s.valid
            fr.append(np.count_nonzero(pred) / np.count_nonzero(s.valid))
            vals.append(vlib.dice(pred, s.target & s.valid) if prim == "dice" else vlib.cl_detection(vlib.skel(pred), s.centre & s.valid, 3.0)[2])
        sweep.append({"threshold": t, "mean": float(np.mean(vals)), "mean_validation_part": float(np.mean([x for x, s in zip(vals, dev) if s.part == "val"])),
                      "marked_fraction": float(np.mean(fr))})
    best = max(sweep, key=lambda r: r["mean"])
    doc["sweep"] = sweep
    doc["best_of_the_grid"] = {"threshold": best["threshold"], "mean": best["mean"], "marked_fraction": best["marked_fraction"]}

    n_bins = len(EDGES) + 1
    hist_all = np.zeros((len(dev), n_bins), np.uint32)
    hist_lab = np.zeros((len(dev), n_bins), np.uint32)
    for i, (z, p, s, r) in enumerate(zip(zs, probs, dev, rows)):
        v = s.valid
        target = s.target & v
        k = int(np.count_nonzero(target))
        flat = np.where(v, z, -np.inf).ravel()
        order = np.argsort(-flat, kind="stable")[:k]
        top = np.zeros(flat.shape, bool)
        top[order] = True
        pf, lf = r["pred_fraction"], r["label_fraction"]
        row = {"sid": s.sid, "part": s.part, prim: r[prim], "dice": r["dice"], "pred_fraction": pf, "label_fraction": lf, "cl_precision": r["cl_precision"], "cl_recall": r["cl_recall"],
               "cl_recall_t1": r["cl_recall_t1"], "break_even_dice": vlib.dice(top.reshape(z.shape), target) if k else float("nan"),
               "ceiling": float(2.0 * min(pf, lf) / (pf + lf)) if pf + lf > 0 else float("nan")}
        row.update(marks(p >= thr, s, test))
        per_image.append(row)
        b = np.searchsorted(EDGES, z[v], side="right")  # bin j holds EDGES[j-1] <= z < EDGES[j]
        hist_all[i] = np.bincount(b, minlength=n_bins)
        hist_lab[i] = np.bincount(np.searchsorted(EDGES, z[target], side="right"), minlength=n_bins)
    doc["per_image"] = per_image
    doc["summary"] = {k: nanmean(per_image, k) for k in per_image[0] if k not in ("sid", "part")}
    doc["summary_validation_part"] = {k: nanmean([r for r in per_image if r["part"] == "val"], k) for k in per_image[0] if k not in ("sid", "part")}
    np.savez_compressed(OUT / f"hist__{rec['name']}.npz", edges=EDGES, hist_all=hist_all, hist_lab=hist_lab, sids=np.array([s.sid for s in dev]),
                        parts=np.array([s.part for s in dev]), n_valid=np.array([np.count_nonzero(s.valid) for s in dev]),
                        n_label=np.array([np.count_nonzero(s.target & s.valid) for s in dev]))
    return doc


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tests", default="giarratano,rose1_dvc,rose1_svc,octa500_3m")
    ap.add_argument("--only", default="")
    ap.add_argument("--redo", action="store_true")
    ap.add_argument("--bar-seeds", default="0", help="seeds of the bar's U-Nets to apply as well (the tables of the report use seed 0)")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    only = [t for t in args.only.split(",") if t]
    for test in args.tests.split(","):
        jobs = []
        for p in sorted(vlib.RUNS_DEV.glob(f"dev__sim__pilot_*__{test}__unet__s*.json")):
            rec = json.loads(p.read_text())
            jobs.append((rec, vlib.SETS / rec["sim_tag"].removeprefix("pilot_")))
        for tag, folder in BAR:
            for seed in [int(x) for x in args.bar_seeds.split(",")]:
                p = vlib.RUNS_DEV / f"dev__sim__{tag}__{test}__unet__s{seed}.json"
                if p.exists():
                    jobs.append((json.loads(p.read_text()), vlib.OCTA / folder))
        jobs = [(r, f) for r, f in jobs if not only or r["sim_tag"] in only]
        jobs = [(r, f) for r, f in jobs if args.redo or not (OUT / f"{r['name']}.json").exists()]
        if not jobs:
            continue
        dev = vlib.real_dev(test)
        for rec, folder in jobs:
            t0 = time.perf_counter()
            weights = vlib.WEIGHTS / f"{rec['sim_tag']}__{test}__unet__s{rec['seed']}.pt"
            doc = one(rec, folder, weights, dev)
            doc["time_s"] = time.perf_counter() - t0
            (OUT / f"{rec['name']}.json").write_text(json.dumps(doc, indent=1))
            th, rp, s = doc["threshold"], doc["reproduce"], doc["summary"]
            print(f"{rec['name']}: threshold mine {th['mine']} record {th['record']} (score {th['score_mine']:.6f} / {th['score_record']:.6f}); "
                  f"scores of the record made again to {rp['largest']:.1e} ({doc['primary']} {rp['primary_mean_mine']:.4f} / {rp['primary_mean_record']:.4f}); "
                  f"label fraction of the set {doc['set_label_fraction']['mine']:.4f} / {doc['set_label_fraction']['record']:.4f}; best of the grid "
                  f"{doc['best_of_the_grid']['mean']:.4f} at {doc['best_of_the_grid']['threshold']}; break-even {s['break_even_dice']:.4f} ({doc['time_s']:.0f} s)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

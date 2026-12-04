"""Every network of this test applied again from its saved weights: how MUCH it marks, on its own pictures and on real ones.

    python -I rescore.py --missing                      every record below that has no reading yet
    python -I rescore.py --records NAME[,NAME] [--redo]

Adapted from the verifier's scripts of the pilot (copied and changed, not imported): pilot/verify/v4_rescore.py (the
threshold chosen again, the record made again, the histograms of the output) and v6b_deep.py (the deep row beyond
the harness's grid). Readers and scores: tlib.py, a copy of the verifier's vlib.py (own code; of the harness only
the definition of the network). No training. No test part (tlib has none). ROSE images are read; nothing of them
is written: the outputs are numbers per image and histograms of a network's output over the pixels of an image
(no positions).

Records read: every development record of a set of this task (tag r2_*), of the bar (earlier simulator, its
stroke-label variant, null set; every seed) and of the pilot's units sets (for the question of the renderer).

Per network, out/rescore/<record>.json:
  set_label_fraction   the share of pixels of the training target on the set's training pictures
  threshold            chosen again on the simulated validation pictures by the protocol's rule, against the record
  own_validation       what the network marks on its own validation pictures at its threshold, what its label marks
                       there, its score there
  reproduce            the scores of the record at the record's threshold, made again (largest difference)
  mask labels (Dice):  readings = Dice and marked fraction on the real development images
                         own       at the threshold of the record
                         graders   at the ONE threshold at which the network marks, on average over the development
                                   images, what the graders mark; with the centre-line scores at that threshold
                         best      at the single threshold with the best mean Dice (uses the real labels: a diagnosis)
                         break_even  marking in EACH image as many pixels as its label holds (an oracle per image)
                       outputs   the largest output on any real pixel; the share of the label's pixels with an
                                 output under 0.01 and under 0.05
  centre-line labels (ROSE-1 deep): sweep = the scores at the thresholds of the grid, below it and beyond it;
                       the largest output; the scores at the fraction of the graders' grown lines
and out/rescore/hist__<record>.npz: per image the histogram of the output (logits, bins of 0.02) over all valid
pixels and over the labelled ones, on the real development images and on the set's own validation pictures; the
Dice and the marked fraction at ANY threshold follow from it (effects.py and report.py use nothing else).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tlib  # noqa: E402

OUT = tlib.OUT / "rescore"
EDGES = np.round(np.arange(-20.0, 20.0 + 1e-9, 0.02), 2)  # bin edges of the histograms, in logits
PATTERNS = ["dev__sim__r2_*__unet__s*.json", "dev__sim__kreitner__*__unet__s*.json", "dev__sim__kreitnerstroke__*__unet__s*.json",
            "dev__sim__nullcurves__*__unet__s*.json", "dev__sim__pilot_units_*__unet__s*.json"]
BELOW = [0.001, 0.005, 0.01, 0.02]
BEYOND = [0.96, 0.97, 0.98, 0.99, 0.995, 0.998, 0.999, 0.9995, 0.9999]
CL_KEYS = ["dice", "cldice", "cl_precision", "cl_recall", "cl_f1", "cl_precision_t1", "cl_recall_t1", "cl_f1_t1", "pred_fraction"]
DEEP_KEYS = ["cl_f1", "cl_precision", "cl_recall", "cl_recall_t1", "zone_cl_precision", "zone_cl_f1", "pred_fraction", "zone_pred_fraction", "zone_fraction",
             "dice_rose_tol", "dice"]


def logits(model, s: tlib.S) -> np.ndarray:
    """The network's output before the sigmoid, standardised and padded as tlib.probability does."""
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


def to_logit(q: float) -> float:
    return float(np.log(q / (1.0 - q)))


def to_prob(z: float) -> float:
    return float(1.0 / (1.0 + np.exp(-z)))


def histograms(zs: list[np.ndarray], samples: list[tlib.S]) -> tuple[np.ndarray, np.ndarray]:
    n_bins = len(EDGES) + 1
    hist_all = np.zeros((len(samples), n_bins), np.uint32)
    hist_lab = np.zeros((len(samples), n_bins), np.uint32)
    for i, (z, s) in enumerate(zip(zs, samples)):
        v = s.valid
        hist_all[i] = np.bincount(np.searchsorted(EDGES, z[v], side="right"), minlength=n_bins)  # bin j holds EDGES[j-1] <= z < EDGES[j]
        hist_lab[i] = np.bincount(np.searchsorted(EDGES, z[s.target & v], side="right"), minlength=n_bins)
    return hist_all, hist_lab


class Curves:
    """Dice per image and mean marked fraction at every bin edge, from the two histograms."""

    def __init__(self, hist_all: np.ndarray, hist_lab: np.ndarray, n_valid: np.ndarray, n_label: np.ndarray) -> None:
        ca = np.cumsum(hist_all[:, ::-1].astype(np.int64), axis=1)[:, ::-1]
        cl = np.cumsum(hist_lab[:, ::-1].astype(np.int64), axis=1)[:, ::-1]
        self.marked = ca[:, 1:].astype(float)  # [image, j]: pixels with an output >= EDGES[j]
        self.hit = cl[:, 1:].astype(float)
        self.n_valid, self.n_label = n_valid.astype(float), n_label.astype(float)
        den = self.marked + self.n_label[:, None]
        self.dice = np.where(den > 0, 2.0 * self.hit / np.maximum(den, 1.0), 1.0)
        self.fraction_per_image = self.marked / self.n_valid[:, None]
        self.fraction = self.fraction_per_image.mean(axis=0)
        self.label_fraction = float((self.n_label / self.n_valid).mean())

    def at_threshold(self, thr: float) -> int:
        return int(np.argmin(np.abs(EDGES - to_logit(thr))))

    def at_fraction(self, f: float) -> int:
        return int(np.argmin(np.abs(self.fraction - f)))

    def best(self) -> int:
        return int(np.argmax(self.dice.mean(axis=0)))

    def reading(self, j: int, val: np.ndarray) -> dict:
        d = self.dice[:, j]
        return {"threshold": to_prob(float(EDGES[j])), "logit": float(EDGES[j]), "fraction": float(self.fraction[j]), "dice": float(d.mean()),
                "dice_validation_part": float(d[val].mean()) if val.any() else None, "dice_training_part": float(d[~val].mean()) if (~val).any() else None}


def own_validation(model, folder: Path, policy: str, prim: str, thr: float, rec: dict) -> tuple[dict, dict, np.ndarray, np.ndarray, list]:
    train_ids, val_ids = tlib.sim_split(folder)
    tr = tlib.sim_samples(folder, policy, train_ids)
    label_fraction = {"mine": float(np.mean([s.target.mean() for s in tr])), "record": rec["sim_label_fraction"], "n_train": len(tr), "n_val": len(val_ids)}
    del tr
    val = tlib.sim_samples(folder, policy, val_ids)
    zs = [logits(model, s) for s in val]
    probs = [sigmoid32(z) for z in zs]
    t_mine, score_mine, grid_scores = tlib.choose_threshold(probs, val, prim)
    threshold = {"mine": t_mine, "record": thr, "score_mine": score_mine, "score_record": rec["select_score"], "same": t_mine == thr,
                 "score_difference": score_mine - rec["select_score"], "validation_pictures": val_ids, "scores_over_the_grid": grid_scores}
    rows = []
    for p, s in zip(probs, val):
        pred = (p >= thr) & s.valid
        row = {"dice": tlib.dice(pred, s.target & s.valid), "pred_fraction": float(np.count_nonzero(pred) / np.count_nonzero(s.valid)),
               "label_fraction": float(np.count_nonzero(s.target & s.valid) / np.count_nonzero(s.valid))}
        if prim == "cl_f1":
            row["cl_precision"], row["cl_recall"], row["cl_f1"] = tlib.cl_detection(tlib.skel(pred), s.centre & s.valid, 3.0)
        rows.append(row)
    own = {k: float(np.mean([r[k] for r in rows])) for k in rows[0]}
    own["largest_output"] = float(max(p.max() for p in probs))
    hist_all, hist_lab = histograms(zs, val)
    return label_fraction, {"threshold": threshold, "own_validation": own}, hist_all, hist_lab, val


def one_mask(rec: dict, folder: Path, weights: Path, dev: list[tlib.S]) -> dict:
    test = rec["test_set"]
    policy = tlib.POLICY[test]
    model = tlib.net(weights)
    thr = rec["threshold"]
    doc: dict = {"record": rec["name"], "tag": rec["sim_tag"], "test": test, "seed": rec["seed"], "threshold_of_the_record": thr, "primary": "dice",
                 "sim_folder": str(folder), "sim_role": rec.get("sim_role", "simulator")}
    doc["set_label_fraction"], more, vh_all, vh_lab, val = own_validation(model, folder, policy, "dice", thr, rec)
    doc.update(more)

    zs = [logits(model, s) for s in dev]
    probs = [sigmoid32(z) for z in zs]
    by_sid = {r["sid"]: r for r in rec["per_image"]}
    is_val = np.array([s.part == "val" for s in dev])
    own_rows = []
    for p, s in zip(probs, dev):
        pred = (p >= thr) & s.valid
        own_rows.append({"dice": tlib.dice(pred, s.target & s.valid), "pred_fraction": float(np.count_nonzero(pred) / np.count_nonzero(s.valid)),
                         "label_fraction": float(np.count_nonzero(s.target & s.valid) / np.count_nonzero(s.valid))})
    doc["reproduce"] = {k: float(max(abs(r[k] - by_sid[s.sid][k]) for r, s in zip(own_rows, dev))) for k in ("dice", "pred_fraction", "label_fraction")}
    doc["reproduce"]["dice_mean_mine"] = float(np.mean([r["dice"] for r in own_rows]))
    doc["reproduce"]["dice_mean_record"] = rec["summary"]["dice"]["mean"]

    hist_all, hist_lab = histograms(zs, dev)
    n_valid = np.array([np.count_nonzero(s.valid) for s in dev])
    n_label = np.array([np.count_nonzero(s.target & s.valid) for s in dev])
    c = Curves(hist_all, hist_lab, n_valid, n_label)
    j_own, j_lab, j_best = c.at_threshold(thr), c.at_fraction(c.label_fraction), c.best()
    readings = {"own": c.reading(j_own, is_val), "graders": c.reading(j_lab, is_val), "best": c.reading(j_best, is_val)}
    readings["own"]["threshold"] = thr
    readings["own"]["dice_exact"] = doc["reproduce"]["dice_mean_mine"]
    readings["own"]["fraction_exact"] = float(np.mean([r["pred_fraction"] for r in own_rows]))
    for key in ("cldice", "cl_precision", "cl_recall", "cl_f1", "cl_precision_t1", "cl_recall_t1", "cl_f1_t1"):
        readings["own"][key] = rec["summary"][key]["mean"]

    # at the graders' mean fraction: the centre-line scores too (they need the marks, not the histogram)
    t_lab = readings["graders"]["threshold"]
    z_lab = readings["graders"]["logit"]
    rows_lab = [tlib.scores(z >= z_lab, s) for z, s in zip(zs, dev)]
    for key in CL_KEYS:
        readings["graders"][key + "_exact" if key in ("dice", "pred_fraction") else key] = float(np.mean([r[key] for r in rows_lab]))

    # an oracle per image: as many pixels as the image's label holds
    be = []
    for z, s in zip(zs, dev):
        target = s.target & s.valid
        k = int(np.count_nonzero(target))
        flat = np.where(s.valid, z, -np.inf).ravel()
        top = np.zeros(flat.shape, bool)
        top[np.argsort(-flat, kind="stable")[:k]] = True
        be.append(tlib.dice(top.reshape(z.shape), target) if k else float("nan"))
    readings["break_even"] = {"dice": float(np.nanmean(be)), "fraction": c.label_fraction}
    doc["readings"] = readings
    doc["label_fraction_real"] = c.label_fraction
    doc["label_fraction_real_validation_part"] = float((n_label / n_valid)[is_val].mean()) if is_val.any() else None

    lab = hist_lab.sum(axis=0).astype(float)
    upper = np.concatenate([EDGES, [np.inf]])  # the upper edge of every bin, in logits

    def below(q: float) -> float:
        return float(lab[upper <= to_logit(q) + 1e-9].sum())

    missed = below(thr)
    doc["outputs"] = {"largest_on_real": float(max(p.max() for p in probs)), "label_left_unmarked": missed / lab.sum(),
                      "of_it_output_under_0.01": below(0.01) / missed if missed else None, "of_it_output_under_0.05": below(0.05) / missed if missed else None,
                      "of_all_label_output_under_0.01": below(0.01) / lab.sum(), "of_all_label_output_under_0.05": below(0.05) / lab.sum()}
    doc["per_image"] = [{"sid": s.sid, "part": s.part, "label_fraction": o["label_fraction"], "dice_own": o["dice"], "pred_fraction_own": o["pred_fraction"],
                         "dice_graders": g["dice"], "pred_fraction_graders": g["pred_fraction"], "cldice_graders": g["cldice"], "cl_precision_graders": g["cl_precision"],
                         "cl_recall_graders": g["cl_recall"], "break_even_dice": b} for s, o, g, b in zip(dev, own_rows, rows_lab, be)]
    np.savez_compressed(OUT / f"hist__{rec['name']}.npz", edges=EDGES, hist_all=hist_all, hist_lab=hist_lab, sids=np.array([s.sid for s in dev]),
                        parts=np.array([s.part for s in dev]), n_valid=n_valid, n_label=n_label,
                        own_hist_all=vh_all, own_hist_lab=vh_lab, own_ids=np.array([s.sid for s in val]),
                        own_n_valid=np.array([np.count_nonzero(s.valid) for s in val]), own_n_label=np.array([np.count_nonzero(s.target & s.valid) for s in val]))
    return doc


def deep_at(probs: list[np.ndarray], dev: list[tlib.S], thr: float) -> dict:
    rows = [tlib.scores(p >= thr, s, deep=True) for p, s in zip(probs, dev)]
    out = {k: float(np.mean([r[k] for r in rows])) for k in DEEP_KEYS}
    val = [r["cl_f1"] for r, s in zip(rows, dev) if s.part == "val"]
    out["cl_f1_validation_part"] = float(np.mean(val)) if val else None
    out["cl_f1_min"], out["cl_f1_max"] = float(min(r["cl_f1"] for r in rows)), float(max(r["cl_f1"] for r in rows))
    out["threshold"] = thr
    out["per_image_cl_f1"] = [r["cl_f1"] for r in rows]
    return out


def marked_fraction(probs: list[np.ndarray], dev: list[tlib.S], thr: float) -> float:
    return float(np.mean([np.count_nonzero((p >= thr) & s.valid) / np.count_nonzero(s.valid) for p, s in zip(probs, dev)]))


def threshold_for(probs: list[np.ndarray], dev: list[tlib.S], target: float) -> float:
    """The threshold at which the mean marked fraction is `target` (bisection in logits)."""
    lo, hi = -25.0, 25.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if marked_fraction(probs, dev, to_prob(mid)) > target:
            lo = mid
        else:
            hi = mid
    return to_prob(0.5 * (lo + hi))


def one_deep(rec: dict, folder: Path, weights: Path, dev: list[tlib.S]) -> dict:
    test = rec["test_set"]
    model = tlib.net(weights)
    thr = rec["threshold"]
    doc: dict = {"record": rec["name"], "tag": rec["sim_tag"], "test": test, "seed": rec["seed"], "threshold_of_the_record": thr, "primary": "cl_f1",
                 "sim_folder": str(folder), "sim_role": rec.get("sim_role", "simulator")}
    doc["set_label_fraction"], more, vh_all, vh_lab, val = own_validation(model, folder, tlib.POLICY[test], "cl_f1", thr, rec)
    doc.update(more)
    zs = [logits(model, s) for s in dev]
    probs = [sigmoid32(z) for z in zs]
    label_fraction = float(np.mean([np.count_nonzero(s.target & s.valid) / np.count_nonzero(s.valid) for s in dev]))
    doc["label_fraction_real"] = label_fraction
    own = deep_at(probs, dev, thr)
    by_sid = {r["sid"]: r for r in rec["per_image"]}
    doc["reproduce"] = {"cl_f1": float(max(abs(a - by_sid[s.sid]["cl_f1"]) for a, s in zip(own["per_image_cl_f1"], dev))),
                        "cl_f1_mean_mine": own["cl_f1"], "cl_f1_mean_record": rec["summary"]["cl_f1"]["mean"]}
    sweep = [deep_at(probs, dev, t) for t in BELOW + tlib.GRID + BEYOND]
    grid = [r for r in sweep if r["threshold"] in tlib.GRID]
    strip = lambda r: {k: v for k, v in r.items() if k != "per_image_cl_f1"}  # noqa: E731
    t_lab = threshold_for(probs, dev, label_fraction)
    doc["readings"] = {"own": strip(own), "graders": strip(deep_at(probs, dev, t_lab)), "best": strip(max(sweep, key=lambda r: r["cl_f1"])),
                       "best_of_the_grid": strip(max(grid, key=lambda r: r["cl_f1"]))}
    doc["sweep"] = [strip(r) for r in sweep]
    doc["per_image"] = [{"sid": s.sid, "part": s.part, "cl_f1_own": a} for s, a in zip(dev, own["per_image_cl_f1"])]
    allp = np.concatenate([p[s.valid] for p, s in zip(probs, dev)])
    doc["outputs"] = {"largest_on_real": float(allp.max()), "quantiles_on_real": {str(q): float(np.quantile(allp, q)) for q in (0.5, 0.9, 0.95, 0.99, 0.999)},
                      "largest_on_own_validation": doc["own_validation"]["largest_output"]}
    hist_all, hist_lab = histograms(zs, dev)
    np.savez_compressed(OUT / f"hist__{rec['name']}.npz", edges=EDGES, hist_all=hist_all, hist_lab=hist_lab, sids=np.array([s.sid for s in dev]),
                        parts=np.array([s.part for s in dev]), n_valid=np.array([np.count_nonzero(s.valid) for s in dev]),
                        n_label=np.array([np.count_nonzero(s.target & s.valid) for s in dev]), own_hist_all=vh_all, own_hist_lab=vh_lab,
                        own_ids=np.array([s.sid for s in val]), own_n_valid=np.array([np.count_nonzero(s.valid) for s in val]),
                        own_n_label=np.array([np.count_nonzero(s.target & s.valid) for s in val]))
    return doc


def wanted() -> list[Path]:
    seen: dict[str, Path] = {}
    for pat in PATTERNS:
        for p in sorted(tlib.RUNS_DEV.glob(pat)):
            seen[p.name] = p
    return [seen[k] for k in sorted(seen)]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--missing", action="store_true")
    ap.add_argument("--records", default="")
    ap.add_argument("--redo", action="store_true")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.records:
        paths = [tlib.RUNS_DEV / (n if n.endswith(".json") else n + ".json") for n in args.records.split(",") if n]
    elif args.missing:
        paths = wanted()
    else:
        ap.error("--missing or --records")
    jobs = []
    for p in paths:
        rec = json.loads(p.read_text())
        if (OUT / f"{rec['name']}.json").exists() and not args.redo:
            continue
        weights = tlib.WEIGHTS / f"{rec['sim_tag']}__{rec['test_set']}__unet__s{rec['seed']}.pt"
        if not weights.exists():
            print(f"{rec['name']}: no weights file {weights.name}; left out", flush=True)
            continue
        jobs.append((rec, Path(rec["sim_folder"]), weights))
    for test in ("octa500_3m", "rose1_svc", "giarratano", "rose1_dvc"):
        mine = [j for j in jobs if j[0]["test_set"] == test]
        if not mine:
            continue
        dev = tlib.real_dev(test)
        for rec, folder, weights in mine:
            t0 = time.perf_counter()
            doc = (one_deep if test == "rose1_dvc" else one_mask)(rec, folder, weights, dev)
            doc["time_s"] = time.perf_counter() - t0
            doc["written"] = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())
            tmp = OUT / f"{rec['name']}.tmp"
            tmp.write_text(json.dumps(doc, indent=1))
            tmp.replace(OUT / f"{rec['name']}.json")
            th, rp, r = doc["threshold"], doc["reproduce"], doc["readings"]
            if test == "rose1_dvc":
                print(f"{rec['name']}: threshold mine {th['mine']} record {th['record']}; record made again to {rp['cl_f1']:.1e} (cl-F1@3 {rp['cl_f1_mean_mine']:.4f} / "
                      f"{rp['cl_f1_mean_record']:.4f}); largest output {doc['outputs']['largest_on_real']:.3f}; best tried {r['best']['cl_f1']:.3f} at {r['best']['threshold']}; "
                      f"at the graders' fraction {r['graders']['cl_f1']:.3f} at {r['graders']['threshold']:.4f} ({doc['time_s']:.0f} s)", flush=True)
            else:
                print(f"{rec['name']}: threshold mine {th['mine']} record {th['record']}; record made again to {rp['dice']:.1e} (Dice {rp['dice_mean_mine']:.4f} / "
                      f"{rp['dice_mean_record']:.4f}); marks {r['own']['fraction_exact']:.4f} of real, {doc['own_validation']['pred_fraction']:.4f} of its own pictures "
                      f"(label {doc['own_validation']['label_fraction']:.4f}), graders {doc['label_fraction_real']:.4f}; at the graders' fraction {r['graders']['dice']:.4f} "
                      f"at {r['graders']['threshold']:.4f}; best {r['best']['dice']:.4f} at {r['best']['threshold']:.4f} ({doc['time_s']:.0f} s)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

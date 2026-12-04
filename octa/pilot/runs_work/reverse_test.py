"""The reverse test: a network trained on REAL labels reads the SIMULATED pictures.

    python -I reverse_test.py train giarratano|octa500_3m [--steps N --out DIR]
    python -I reverse_test.py apply [--sets a,b,...]

train   the harness's U-Net on the real training part of Giarratano (every visible vessel) or of
        OCTA-500 3 mm (large vessels), with the harness's own functions and settings, exactly as
        its row "all real labels" is trained (experiments.supervised -> train.run_and_score:
        seed 0, STEPS_FULL steps, LR_SCRATCH, the window and the standardisation of the test set,
        threshold chosen on the real validation part) but for one thing: the real TEST part is
        not loaded and not scored. Writes reverse/train__<set>__unet__s0.json and the weights
        (reverse/weights/; open data only, no ROSE). The record says whether threshold and
        validation score are those of the harness's own record sup__<set>__unet__s0.
apply   each of the two networks on every picture of each simulated superficial set, scored with
        the harness's metrics.score against the set's own label of the same policy (labels/all
        for the Giarratano network, labels/large for the OCTA-500 network), and what it marks and
        misses there by the set's own labels. The Giarratano network has only ever seen regions
        of 91 x 91 px standardised by their own grey values, so each picture is also read as nine
        tiles of 91 x 91 px (a 3 x 3 grid about the middle), which is the like-for-like reading.
        Writes reverse/apply__<net>__<set>.json and reverse/summary.json.

ROSE is not used anywhere in this file.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
CODE = OCTA / "eval" / "code"
SETS = OCTA / "pilot" / "sets"
WORK = OCTA / "pilot" / "runs_work"
REVERSE = WORK / "reverse"
SVC6 = ["units_export_svc", "trees_export_svc", "units_physics_svc", "trees_physics_svc", "mesh_physics_svc", "meshnotwigs_physics_svc"]
REAL = {"giarratano": "all", "octa500_3m": "large"}  # real set -> label policy (folder) of a simulated set
TILE = 91  # px, the size of a Giarratano region
ZONE_DISC_PX = 15.0  # a region "holds the avascular zone" when a disc of this radius fits where nothing is labelled

sys.path.insert(0, str(CODE))  # the harness's own modules; nothing of them is changed
import numpy as np  # noqa: E402
from scipy import ndimage as ndi  # noqa: E402

import datasets  # noqa: E402
import experiments as ex  # noqa: E402
import metrics  # noqa: E402
import models  # noqa: E402
import simset  # noqa: E402
import train  # noqa: E402
from datasets import Sample  # noqa: E402


def weights_file(real: str, out: Path) -> Path:
    return out / "weights" / f"real_{real}__unet__s0.pt"


def record_file(real: str, out: Path) -> Path:
    return out / f"train__{real}__unet__s0.json"


def rows_summary(rows: list[dict]) -> dict:
    keys = [k for k in rows[0] if isinstance(rows[0][k], float)]
    out = {}
    for k in keys:
        v = np.array([r[k] for r in rows if k in r and r[k] is not None and not np.isnan(r[k])], float)
        if len(v):
            out[k] = {"mean": float(v.mean()), "sd": float(v.std(ddof=1)) if len(v) > 1 else 0.0, "n": int(len(v))}
    return out


def largest_free_disc(label: np.ndarray) -> float:
    """Radius in px of the largest disc that holds no labelled pixel and lies inside the region."""
    free = np.pad(~label, 1, constant_values=False)
    return float(ndi.distance_transform_edt(free).max())


def do_train(real: str, steps: int | None, out: Path) -> int:
    import torch

    rec_path, w_path = record_file(real, out), weights_file(real, out)
    if rec_path.exists() and w_path.exists():
        print(f"{rec_path.name}: has a record; not trained again")
        return 0
    out.mkdir(parents=True, exist_ok=True)
    w_path.parent.mkdir(parents=True, exist_ok=True)
    info = datasets.INFO[real]
    seed = ex.SEED
    steps = steps or ex.STEPS_FULL[real]
    train_s = datasets.load(real, "train")
    val_s = datasets.load(real, "val")
    # the lines of train.run_and_score, without its test images
    train.set_seed(seed)
    model = models.build("unet")
    items = train.make_items(train_s)
    fitted = train.fit(model, items, steps, info.crop, info.norm_scope, ex.LR_SCRATCH, seed)
    t0 = time.perf_counter()
    probs_val = train.predict(model, val_s)
    thr, select_score = train.choose_threshold(probs_val, val_s, info)
    rows_val = train.evaluate(probs_val, val_s, thr, info)
    rows_train = train.evaluate(train.predict(model, train_s), train_s, thr, info)
    for rows, samples in ((rows_val, val_s), (rows_train, train_s)):
        for r, s in zip(rows, samples):
            r["largest_free_disc_px"] = largest_free_disc(s.target)
    torch.save(model.state_dict(), w_path)
    harness = None
    sup = OCTA / "eval" / "runs" / f"sup__{real}__unet__s0.json"
    if sup.exists() and steps == ex.STEPS_FULL[real]:
        h = json.loads(sup.read_text())
        harness = {"record": h["name"], "threshold": h["threshold"], "select_score": h["select_score"], "loss_first": h["loss_first"], "loss_last": h["loss_last"],
                   "threads": h.get("threads"), "same_threshold": h["threshold"] == thr, "select_score_difference": select_score - h["select_score"],
                   "same_losses": abs(h["loss_first"] - fitted["loss_first"]) < 1e-9 and abs(h["loss_last"] - fitted["loss_last"]) < 1e-9}
    record = {
        "name": rec_path.stem, "real_set": real, "net": "unet", "parameters": models.count_parameters(model), "n_train": len(train_s), "n_select": len(val_s),
        "steps": steps, "batch": train.BATCH, "crop": info.crop, "norm_scope": info.norm_scope, "lr": ex.LR_SCRATCH, "seed": seed, "threshold": thr,
        "select_score": select_score, "threads": torch.get_num_threads(), "load_average": os.getloadavg()[0], **{k: v for k, v in fitted.items() if k != "curve"},
        "eval_time_s": time.perf_counter() - t0, "train_source": "real labels, whole training part", "select_on": "real validation part",
        "test_part": "not loaded, not scored", "harness_record_of_the_same_training": harness,
        "validation_part": {"summary": rows_summary(rows_val), "per_image": rows_val},
        "training_part_seen_in_training": {"summary": rows_summary(rows_train), "per_image": rows_train},
        "written": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    tmp = rec_path.with_suffix(".tmp")
    tmp.write_text(json.dumps(record, indent=1))
    tmp.replace(rec_path)
    print(f"{rec_path.name}: {steps} steps in {fitted['train_time_s']:.0f} s, threshold {thr}, Dice on the validation part {select_score:.4f}"
          + (f"; harness record {harness['record']}: threshold {harness['threshold']}, {harness['select_score']:.4f}" if harness else ""))
    return 0


def load_net(real: str, out: Path):
    import torch

    rec = json.loads(record_file(real, out).read_text())
    model = models.build("unet")
    model.load_state_dict(torch.load(weights_file(real, out), map_location="cpu", weights_only=True))
    probs = train.predict(model, datasets.load(real, "val"))
    thr, score = train.choose_threshold(probs, datasets.load(real, "val"), datasets.INFO[real])
    if thr != rec["threshold"] or abs(score - rec["select_score"]) > 1e-4:
        raise RuntimeError(f"the weights of {real} are not the network of its record: threshold {thr}, score {score}; record {rec['threshold']}, {rec['select_score']}")
    return model, rec["threshold"]


def sim_all(folder: Path, policy_info) -> list[Sample]:
    """Every picture of a simulated set (training and validation part of the harness's reader) with the label of one policy."""
    a, _ = simset.load(folder, policy_info, "train")
    b, _ = simset.load(folder, policy_info, "val")
    return a + b


def mask_of(folder: Path, sub: str, sid: str) -> np.ndarray:
    return simset._mask(folder / "labels" / sub / f"{sid}.png")


def share(a: np.ndarray, b: np.ndarray) -> float:
    """|a and b| / |a|; NaN for an empty a."""
    n = np.count_nonzero(a)
    return float(np.count_nonzero(a & b) / n) if n else float("nan")


def zscore(image: np.ndarray) -> np.ndarray:
    return (image - image.mean()) / (image.std() + 1e-6)


def what_octa500(pred: np.ndarray, large: np.ndarray, thick: np.ndarray, every: np.ndarray, image: np.ndarray) -> dict:
    """Where the prediction of the large-vessel network lies, by the set's own labels."""
    z = zscore(image)
    sk = metrics.skeleton(pred)
    sl = metrics.skeleton(large)
    near_large = ndi.distance_transform_edt(~sl) <= 3.0 if sl.any() else np.zeros(pred.shape, bool)
    far = sk & ~near_large  # predicted centre line with no large vessel within 3 px
    n_far = np.count_nonzero(far)
    found = ndi.distance_transform_edt(~sk) <= 3.0 if sk.any() else np.zeros(pred.shape, bool)
    out = {
        "pred_in_large": share(pred, large), "pred_in_thick_not_large": share(pred, thick & ~large), "pred_in_all_only": share(pred, every & ~thick & ~large),
        "pred_in_nothing": share(pred, ~every & ~thick & ~large), "large_found": share(large, pred),
        "far_line_share": float(n_far / max(1, np.count_nonzero(sk))),
        "far_line_on_thick": share(far, thick), "far_line_on_all_only": share(far, every & ~thick), "far_line_on_nothing": share(far, ~every & ~thick),
        "pred_width_px": float(np.count_nonzero(pred) / max(1, np.count_nonzero(sk))), "label_width_px": float(np.count_nonzero(large) / max(1, np.count_nonzero(sl))),
        "label_line_missed_share": share(sl, ~found),
        "grey_z_on_label_line_found": float(z[sl & found].mean()) if (sl & found).any() else float("nan"),
        "grey_z_on_label_line_missed": float(z[sl & ~found].mean()) if (sl & ~found).any() else float("nan"),
    }
    return out


def what_giarratano(pred: np.ndarray, every: np.ndarray, thick: np.ndarray, image: np.ndarray) -> dict:
    """What the every-vessel network finds of the set's label, wide vessels and capillaries apart, and where its extra marks lie."""
    z = zscore(image)
    wide = every & thick
    cap = every & ~thick
    extra = pred & ~every
    missed_cap = cap & ~pred
    found_cap = cap & pred
    return {
        "precision": share(pred, every), "recall": share(every, pred), "recall_wide": share(wide, pred), "recall_capillary_part": share(cap, pred),
        "wide_share_of_label": float(np.count_nonzero(wide) / max(1, np.count_nonzero(every))),
        "extra_share_of_pred": share(pred, ~every),
        "extra_within_2px_of_label": share(extra, ndi.binary_dilation(every, iterations=2)),
        "grey_z_capillary_found": float(z[found_cap].mean()) if found_cap.any() else float("nan"),
        "grey_z_capillary_missed": float(z[missed_cap].mean()) if missed_cap.any() else float("nan"),
        "grey_z_extra": float(z[extra].mean()) if extra.any() else float("nan"),
        "grey_z_background_unmarked": float(z[~every & ~pred].mean()) if (~every & ~pred).any() else float("nan"),
    }


def tiles_of(s: Sample) -> list[tuple[str, Sample, tuple[slice, slice]]]:
    """Nine tiles of 91 x 91 px about the middle of a picture: 'centre', 'edge' (4) and 'corner' (4)."""
    h, w = s.image.shape
    y0, x0 = (h - 3 * TILE) // 2, (w - 3 * TILE) // 2
    out = []
    for i in range(3):
        for j in range(3):
            sl = (slice(y0 + i * TILE, y0 + (i + 1) * TILE), slice(x0 + j * TILE, x0 + (j + 1) * TILE))
            where = "centre" if (i, j) == (1, 1) else ("edge" if 1 in (i, j) else "corner")
            out.append((where, Sample(f"{s.sid}_t{i}{j}", s.group, s.image[sl], s.target[sl]), sl))
    return out


def do_apply(names: list[str], out: Path) -> int:
    info_g, info_o = datasets.INFO["giarratano"], datasets.INFO["octa500_3m"]
    nets = {real: load_net(real, out) for real in REAL}
    for name in names:
        folder = SETS / name
        # --- the OCTA-500 network: whole pictures, label 'large'
        path = out / f"apply__octa500_3m__{name}.json"
        if not path.exists():
            t0 = time.perf_counter()
            model, thr = nets["octa500_3m"]
            samples = sim_all(folder, info_o)
            probs = train.predict(model, samples)
            rows = train.evaluate(probs, samples, thr, info_o)
            for r, s, p in zip(rows, samples, probs):
                r.update(what_octa500(p >= thr, s.target, mask_of(folder, "thick", s.sid), mask_of(folder, "all", s.sid), s.image))
            doc = {"net": "unet trained on the real OCTA-500 3 mm training labels (large vessels)", "threshold": thr, "set": name, "label": "labels/large",
                   "n": len(rows), "summary": rows_summary(rows), "per_image": rows, "time_s": time.perf_counter() - t0, "written": time.strftime("%Y-%m-%d %H:%M:%S")}
            path.write_text(json.dumps(doc, indent=1))
            s = doc["summary"]
            print(f"octa500 net on {name}: Dice {s['dice']['mean']:.3f} +- {s['dice']['sd']:.3f}, predicted/labelled {s['pred_fraction']['mean']:.3f}/{s['label_fraction']['mean']:.3f}, "
                  f"cl-prec@3 {s['cl_precision']['mean']:.3f} cl-rec@3 {s['cl_recall']['mean']:.3f} ({doc['time_s']:.0f} s)", flush=True)
        # --- the Giarratano network: nine tiles of 91 px per picture (as it was trained), and the whole picture
        path = out / f"apply__giarratano__{name}.json"
        if not path.exists():
            t0 = time.perf_counter()
            model, thr = nets["giarratano"]
            samples = sim_all(folder, info_g)
            whole_rows = train.evaluate(train.predict(model, samples), samples, thr, info_g)
            tile_rows = []
            for s in samples:
                thick = mask_of(folder, "thick", s.sid)
                for where, t, sl in tiles_of(s):
                    p = train.predict(model, [t])[0]
                    r = train.evaluate([p], [t], thr, info_g)[0]
                    r.update(where=where, eye=s.sid.split("_")[0], largest_free_disc_px=largest_free_disc(t.target))
                    r.update(what_giarratano(p >= thr, t.target, thick[sl], t.image))
                    tile_rows.append(r)
            by = {w: rows_summary([r for r in tile_rows if r["where"] == w]) for w in ("centre", "edge", "corner")}
            by["all_nine"] = rows_summary(tile_rows)
            by["beside_the_centre"] = rows_summary([r for r in tile_rows if r["where"] != "centre"])
            doc = {"net": "unet trained on the real Giarratano training labels (every visible vessel)", "threshold": thr, "set": name, "label": "labels/all",
                   "tiles": {"size_px": TILE, "per_picture": 9, "n": len(tile_rows), "summary_by_place": by, "per_tile": tile_rows},
                   "whole_pictures": {"n": len(whole_rows), "summary": rows_summary(whole_rows), "per_image": whole_rows},
                   "time_s": time.perf_counter() - t0, "written": time.strftime("%Y-%m-%d %H:%M:%S")}
            path.write_text(json.dumps(doc, indent=1))
            a, c, b = by["all_nine"], by["centre"], by["beside_the_centre"]
            print(f"giarratano net on {name}: tiles Dice {a['dice']['mean']:.3f} (centre {c['dice']['mean']:.3f}, beside {b['dice']['mean']:.3f}), predicted/labelled "
                  f"{a['pred_fraction']['mean']:.3f}/{a['label_fraction']['mean']:.3f}; whole pictures Dice {doc['whole_pictures']['summary']['dice']['mean']:.3f} ({doc['time_s']:.0f} s)", flush=True)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["train", "apply"])
    ap.add_argument("real", nargs="?", choices=sorted(REAL))
    ap.add_argument("--steps", type=int, default=None, help="for a trial only; the record of a trial must go to another --out")
    ap.add_argument("--out", type=Path, default=REVERSE)
    ap.add_argument("--sets", default=",".join(SVC6))
    args = ap.parse_args()
    if args.what == "train":
        if args.real is None:
            ap.error("train needs the real set: giarratano or octa500_3m")
        if args.steps is not None and args.out.resolve() == REVERSE.resolve():
            ap.error("--steps is for trials: give another --out")
        return do_train(args.real, args.steps, args.out)
    return do_apply(args.sets.split(","), args.out)


if __name__ == "__main__":
    sys.exit(main())

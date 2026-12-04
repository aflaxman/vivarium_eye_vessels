"""The tracer beside the hand tracings of Giarratano's regions 1 to 30 (never a test region).

    python run_tracer.py search    -> out/tracer_search.json   (regions 1 to 21: cut and least piece by centre-line F1)
    python run_tracer.py compare   -> out/tracer_giarratano.json (regions 1 to 30: how the tracer differs from the hand)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cont_measures as cm
import pictures as pc
import tracer as tr

OUT = Path(__file__).resolve().parent.parent / "out"
rd = pc.rd


def load(numbers: list[str] | None = None) -> list[dict]:
    from PIL import Image

    out = []
    for item in pc.giarratano(numbers):
        img = rd.read_grey(item["slabs"]["superficial"]).astype(float)
        label = np.asarray(Image.open(item["label"]).convert("L")) > 127
        out.append({"key": item["key"], "um": item["um"], "img": img, "label": label, "on_fovea": bool((ndi.distance_transform_edt(~label) * item["um"]).max() >= 100.0)})
    return out


def search() -> None:
    regions = load(pc.giarratano_training())
    cuts = [round(c, 3) for c in np.arange(0.15, 0.551, 0.025)]
    leasts = [0.0, 20.0, 30.0, 40.0, 60.0]
    hands = [tr.hand_skeleton(r["label"]) for r in regions]
    crests = [cm.crests(r["img"], r["um"], None, cm.white(r["img"])) for r in regions]
    table = []
    for cut in cuts:
        for least in leasts:
            f1, f2, ratio = [], [], []
            for r, hand, c in zip(regions, hands, crests):
                mine = tr.trace(r["img"], r["um"], cut=cut, least_um=least, crest=c)
                f1.append(tr.agreement(mine, hand, 1.0)["f1"])
                f2.append(tr.agreement(mine, hand, 2.0)["f1"])
                ratio.append(mine.sum() / max(hand.sum(), 1))
            table.append({"cut": cut, "least_um": least, "f1_tolerance_1px": float(np.nanmean(f1)), "f1_tolerance_2px": float(np.nanmean(f2)), "length_over_hand": float(np.mean(ratio))})
    best = max(table, key=lambda row: row["f1_tolerance_1px"])
    result = {"regions": [r["key"] for r in regions], "score": "mean centre-line F1 at a tolerance of 1 pixel against the skeleton of the hand tracing", "best": best, "in_tracer_py": {"cut": tr.TRACER_CUT, "least_um": tr.TRACER_LEAST_UM}, "table": table}
    (OUT / "tracer_search.json").write_text(json.dumps(result, indent=1) + "\n")
    print("best:", best)
    for row in sorted(table, key=lambda row: -row["f1_tolerance_1px"])[:8]:
        print(row)
    print("flat around the best? rows within 0.005 of it:", sum(row["f1_tolerance_1px"] >= best["f1_tolerance_1px"] - 0.005 for row in table))


def runs_of(mask_on_skeleton: np.ndarray, um: float) -> np.ndarray:
    """Lengths (um, pixels times pixel size) of the connected pieces of a subset of a skeleton."""
    labels, count = ndi.label(mask_on_skeleton, structure=cm.EIGHT)
    return np.bincount(labels.ravel(), minlength=count + 1)[1:] * um if count else np.zeros(0)


def compare() -> None:
    regions = load()
    train = set(pc.giarratano_training())
    rows = []
    for r in regions:
        img, um, label = r["img"], r["um"], r["label"]
        w = cm.white(img)
        c = cm.crests(img, um, None, w)
        hand = tr.hand_skeleton(label)
        mine = tr.trace(img, um, crest=c)
        filt_mask = tr.harness_filter(img)
        filt = tr.hand_skeleton(filt_mask)
        row = {"key": r["key"], "part": "train" if r["key"] in train else "val", "on_fovea": r["on_fovea"], "W": w, "label_fraction": float(label.mean())}
        row["hand"] = tr.tracing_measures(hand, um)
        row["tracer"] = tr.tracing_measures(mine, um)
        row["filter"] = tr.tracing_measures(filt, um)
        row["hand"]["stroke_width_um"] = float(label.sum() * um / max(hand.sum(), 1))
        row["filter"]["stroke_width_um"] = float(filt_mask.sum() * um / max(filt.sum(), 1))
        row["filter_dice"] = float(2 * (filt_mask & label).sum() / max(filt_mask.sum() + label.sum(), 1))
        for tol in (1.0, 2.0):
            a = tr.agreement(mine, hand, tol)
            row[f"tracer_vs_hand_{tol:g}px"] = {"precision": a["a_in_b"], "recall": a["b_in_a"], "f1": a["f1"]}
            a = tr.agreement(filt, hand, tol)
            row[f"filter_vs_hand_{tol:g}px"] = {"precision": a["a_in_b"], "recall": a["b_in_a"], "f1": a["f1"]}
        # how the tracer differs from the hand
        bright = c["brightness"] / w
        to_mine = ndi.distance_transform_edt(~mine)
        to_hand = ndi.distance_transform_edt(~hand)
        hand_only = hand & (to_mine > 1.5)
        mine_only = mine & (to_hand > 1.5)
        local = ndi.maximum_filter(bright, size=3)  # the brightest pixel next to a hand stroke: the stroke may lie a pixel beside the crest
        d = {"hand_only_share": float(hand_only.sum() / max(hand.sum(), 1)), "tracer_only_share": float(mine_only.sum() / max(mine.sum(), 1))}
        if hand_only.any():
            d["brightness_under_hand_only"] = float(np.median(local[hand_only]))
            lengths = runs_of(hand_only, um)
            d["hand_only_share_in_stretches_under_40um"] = float(lengths[lengths < 40.0].sum() / lengths.sum())
            d["hand_only_stretch_median_um"] = float(np.median(lengths))
        if (hand & ~hand_only).any():
            d["brightness_under_matched_hand"] = float(np.median(local[hand & ~hand_only]))
        if mine_only.any():
            d["brightness_on_tracer_only"] = float(np.median(bright[mine_only]))
            lengths = runs_of(mine_only, um)
            d["tracer_only_share_in_stretches_under_40um"] = float(lengths[lengths < 40.0].sum() / lengths.sum())
        d["floor_under_no_line"] = float(np.median(bright[(to_hand > 2.5) & (to_mine > 2.5)])) if ((to_hand > 2.5) & (to_mine > 2.5)).any() else float("nan")
        row["difference"] = d
        # the tracer at the cut where it draws as much line as the hand
        target = row["hand"]["length_mm_per_mm2"]
        cuts = np.arange(0.1, 0.71, 0.02)
        lengths = [tr.tracing_measures(tr.trace(img, um, cut=float(cut), crest=c), um)["length_mm_per_mm2"] for cut in cuts]
        cut_eq = cm.crossing_down(cuts, np.array(lengths), target)
        if np.isfinite(cut_eq):
            eq = tr.tracing_measures(tr.trace(img, um, cut=float(cut_eq), crest=c), um)
            row["tracer_at_equal_length"] = {"cut": float(cut_eq), **eq}
        # the tracer without removal of short pieces and at other cuts (does the comparison hang on the cut?)
        row["tracer_by_cut"] = {f"{cut:g}": {k: v for k, v in tr.tracing_measures(tr.trace(img, um, cut=cut, crest=c), um).items() if k in ("length_mm_per_mm2", "ends_per_mm", "share_in_links", "share_in_islands", "share_of_picture_in_cells", "largest_piece_share")} for cut in (0.2, 0.25, 0.3, 0.35, 0.4, 0.5)}
        rows.append(row)
    (OUT / "tracer_giarratano.json").write_text(json.dumps({"tracer": {"cut": tr.TRACER_CUT, "least_um": tr.TRACER_LEAST_UM}, "harness_filter": tr.HARNESS_VESSELNESS, "regions": rows}, indent=1, default=float) + "\n")

    def med(values):
        v = np.array([x for x in values if x is not None and np.isfinite(x)], dtype=float)
        return (float(np.median(v)), float(np.quantile(v, 0.25)), float(np.quantile(v, 0.75))) if v.size else (float("nan"),) * 3

    for group, pick in (("beside the fovea", [r for r in rows if not r["on_fovea"]]), ("on the fovea", [r for r in rows if r["on_fovea"]]), ("validation part, beside the fovea", [r for r in rows if not r["on_fovea"] and r["part"] == "val"])):
        print(f"--- {group}: {len(pick)} regions")
        for key in ("length_mm_per_mm2", "ends_per_mm", "largest_piece_share", "share_in_links", "share_in_spurs", "share_in_islands", "junction_pixels_per_mm", "share_of_picture_in_cells", "cells_per_mm2", "cell_area_median_um2", "cell_elongation_median", "drawn_fraction"):
            line = f"{key:28s}"
            for who in ("hand", "tracer", "filter", "tracer_at_equal_length"):
                m = med([r.get(who, {}).get(key) for r in pick])
                line += f" | {who[:12]:12s} {m[0]:8.3f} ({m[1]:.3f} to {m[2]:.3f})"
            print(line)
        for key in ("tracer_vs_hand_1px", "tracer_vs_hand_2px", "filter_vs_hand_1px", "filter_vs_hand_2px"):
            print(f"{key:28s} precision {med([r[key]['precision'] for r in pick])[0]:.3f} recall {med([r[key]['recall'] for r in pick])[0]:.3f} F1 {med([r[key]['f1'] for r in pick])[0]:.3f}")
        print("filter Dice (mean)", float(np.mean([r["filter_dice"] for r in pick])), "| equal-length cut", med([r.get("tracer_at_equal_length", {}).get("cut") for r in pick]))
        for key in ("hand_only_share", "tracer_only_share", "brightness_under_hand_only", "brightness_under_matched_hand", "brightness_on_tracer_only", "floor_under_no_line", "hand_only_share_in_stretches_under_40um", "hand_only_stretch_median_um", "tracer_only_share_in_stretches_under_40um"):
            m = med([r["difference"].get(key) for r in pick])
            print(f"   {key:44s} {m[0]:.3f} ({m[1]:.3f} to {m[2]:.3f})")
    print("filter Dice over all 30 (the harness recorded 0.861):", float(np.mean([r["filter_dice"] for r in rows])))


if __name__ == "__main__":
    {"search": search, "compare": compare}[sys.argv[1]]()

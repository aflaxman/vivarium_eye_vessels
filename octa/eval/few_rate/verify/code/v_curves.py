"""Is a difference between two arms one of the THRESHOLD? From the cells that the checker trained again (out/retrain__own__*.json),
which hold the validation Dice at every threshold and threshold-free scores of the network's output. No PyTorch.

ROSE-1 superficial, k = 20, draw 1: the four arms of start (scratch / g1s_units_svc) x rate (0.0003 / 0.002), as far as they are there.
For each arm: the Dice at the threshold that the k images chose, the best Dice that ANY threshold of the wider grid gives on
the validation part (an oracle: it uses the validation labels and is a diagnostic only), the soft Dice and the cross-entropy
of the outputs (no threshold at all), and the marked share. Then the differences between arms by each of these measures.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "out"


def load(variant: str, test: str, k: int, draw: int, init: str) -> dict | None:
    p = OUT / f"retrain__own__{variant}__{test}__k{k}__d{draw}__{init}.json"
    return json.loads(p.read_text()) if p.exists() else None


def measures(r: dict) -> dict:
    curve, grid = r["val_dice_at_every_threshold"], r["thresholds"]
    best = max(range(len(curve)), key=lambda i: curve[i])
    tf = r["val_threshold_free"]
    m = lambda v: sum(v) / len(v)  # noqa: E731
    at = {t: c for t, c in zip(grid, curve)}
    return {"dice_at_the_chosen_threshold": r["val_dice_mean"], "chosen_threshold": r["threshold"], "best_dice_over_all_thresholds": curve[best], "threshold_of_the_best": grid[best],
            "dice_at_0.4": at[0.4], "dice_at_0.5": at[0.5], "dice_at_0.6": at[0.6], "soft_dice": m(tf["soft_dice"]), "cross_entropy": m(tf["cross_entropy"]),
            "marked_share": m(tf["marked_share_at_the_threshold"]), "labelled_share": m(tf["labelled_share"]), "fit_on_the_k_images": r["fit_on_the_k_images"],
            "identical_to_its_record": r.get("identical", (r.get("against_the_record") or {}).get("identical")), "steps": r["steps"], "lr": r["lr"]}


def main() -> int:
    arms = {"scratch at 0.002 (base)": ("base", "scratch"), "scratch at 0.0003 (SLOW)": ("slow", "scratch"),
            "g1s_units_svc at 0.0003 (first test)": ("base", "g1s_units_svc"), "g1s_units_svc at 0.002 (RATE)": ("rate", "g1s_units_svc")}
    got = {}
    print("ROSE-1 superficial, k = 20, draw 1 (5 validation images; the validation part is not clean for the project's pictures)")
    for name, (variant, init) in arms.items():
        r = load(variant, "rose1_svc", 20, 1, init)
        if r is None:
            print(f"  {name:38s} not trained again")
            continue
        got[name] = measures(r)
        g = got[name]
        print(f"  {name:38s} Dice {g['dice_at_the_chosen_threshold']:.4f} at {g['chosen_threshold']}; best over all thresholds {g['best_dice_over_all_thresholds']:.4f} at {g['threshold_of_the_best']}; "
              f"at 0.4 / 0.5 / 0.6: {g['dice_at_0.4']:.4f} / {g['dice_at_0.5']:.4f} / {g['dice_at_0.6']:.4f}; soft Dice {g['soft_dice']:.4f}; cross-entropy {g['cross_entropy']:.4f}; "
              f"marked {g['marked_share']:.3f} (labelled {g['labelled_share']:.3f}); fit {g['fit_on_the_k_images']:.4f}; identical to its record: {g['identical_to_its_record']}")
    pairs = [("what the higher rate does to scratch", "scratch at 0.002 (base)", "scratch at 0.0003 (SLOW)"),
             ("what the higher rate does to g1s_units_svc", "g1s_units_svc at 0.002 (RATE)", "g1s_units_svc at 0.0003 (first test)"),
             ("the first test's difference (start at 0.0003 minus scratch at 0.002)", "g1s_units_svc at 0.0003 (first test)", "scratch at 0.002 (base)"),
             ("start minus scratch, both at 0.0003", "g1s_units_svc at 0.0003 (first test)", "scratch at 0.0003 (SLOW)"),
             ("start minus scratch, both at 0.002", "g1s_units_svc at 0.002 (RATE)", "scratch at 0.002 (base)")]
    diffs = {}
    print("  differences (a minus b):                                              at the chosen threshold | at each arm's best threshold | soft Dice | cross-entropy (lower is better)")
    for name, a, b in pairs:
        if a in got and b in got:
            d = {key: got[a][key] - got[b][key] for key in ("dice_at_the_chosen_threshold", "best_dice_over_all_thresholds", "soft_dice", "cross_entropy")}
            diffs[name] = d
            print(f"  {name:70s} {d['dice_at_the_chosen_threshold']:+.4f} | {d['best_dice_over_all_thresholds']:+.4f} | {d['soft_dice']:+.4f} | {d['cross_entropy']:+.4f}")
    extra = {}
    for label, key in (("Giarratano k = 1 draw 0, RATE g1_units_svc", ("rate", "giarratano", 1, 0, "g1_units_svc")), ("ROSE-1 superficial k = 20 draw 2, LONG g1s_units_svc", ("long", "rose1_svc", 20, 2, "g1s_units_svc"))):
        r = load(*key)
        if r is not None:
            extra[label] = measures(r)
            g = extra[label]
            print(f"\n  {label}: Dice {g['dice_at_the_chosen_threshold']:.4f} at {g['chosen_threshold']}; best over all thresholds {g['best_dice_over_all_thresholds']:.4f} at {g['threshold_of_the_best']}; "
                  f"soft Dice {g['soft_dice']:.4f}; cross-entropy {g['cross_entropy']:.4f}; marked {g['marked_share']:.3f} (labelled {g['labelled_share']:.3f}); identical to its record: {g['identical_to_its_record']}")
    (OUT / "curves.json").write_text(json.dumps({"rose1_svc_k20_draw1": got, "differences": diffs, "other_cells": extra}, indent=1))
    print("\nwritten:", OUT / "curves.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())

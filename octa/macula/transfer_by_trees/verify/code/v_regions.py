"""From verify/work/score_<TEST>.json (my own scoring of the saved networks): is my scoring the records'? what do the
readings become at a threshold chosen on the validation part (said for description only), at equal amount, and with the
score restricted to the ring of 0.6 to 1.4 mm about the fovea, to the disc inside it and to the rest?

    /opt/vev/bin/python -I verify/code/v_regions.py [TEST ...]  ->  verify/work/v_regions.json, printed
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

V = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees/verify")
SET = {"octa500_3m": "g1lumen_units_inner", "giarratano": "g1_units_svc", "rose1_svc": "g1s_units_svc", "rose1_dvc": "g1_units_dvc"}
FLOOR = {"octa500_3m": 0.010, "giarratano": 0.010, "rose1_svc": 0.010, "rose1_dvc": 0.066}
ROOTS, SEEDS = ["U", "S", "Bs"], [0, 1, 2]


def rule(d: list[float], floor: float) -> str:
    m, s = float(np.mean(d)), float(np.std(d, ddof=1))
    one = all(x > 0 for x in d) or all(x < 0 for x in d)
    return ("better" if m > 0 else "worse") if (one and abs(m) > s and not abs(m) < floor) else "nothing"


def main() -> None:
    tests = sys.argv[1:] or [t for t in SET if (V / "work" / f"score_{t}.json").exists()]
    out = {}
    for t in tests:
        d = json.loads((V / "work" / f"score_{t}.json").read_text())
        N = d["networks"]
        name = lambda root, s: f"tbt__tbt_{root}_{SET[t]}__{t}__unet__s{s}"  # noqa: E731
        T: dict = {}
        # ---- my scoring against the records
        T["scored_again"] = {"networks": len(N), "threshold_1_same": sum(r["threshold_1_mine"] == r["threshold_1_record"] for r in N.values()),
                             "threshold_2_same": sum(r["threshold_2_mine"] == r["threshold_2_record"] for r in N.values()),
                             "largest_difference_of_a_score_reading_1": max((r["largest_difference_to_the_record_reading_1"] for r in N.values() if r["largest_difference_to_the_record_reading_1"] is not None), default=None),
                             "largest_difference_of_a_score_reading_2": max((r["largest_difference_to_the_record_reading_2"] for r in N.values() if r["largest_difference_to_the_record_reading_2"] is not None), default=None),
                             "largest_difference_of_a_select_score": max(abs((r.get("select_score_1_mine") or r["select_score_1_record"]) - r["select_score_1_record"]) for r in N.values()),
                             "my_dice_against_the_harness": max(r["my_dice_against_the_harness_dice"] for r in N.values())}
        print(f"\n=== {t}: scored again: {T['scored_again']}")
        # ---- other thresholds
        for label, get in (("reading_1", lambda r: r["primary_1"]), ("reading_2", lambda r: r["primary_2"]), ("best_threshold_on_the_validation_part", lambda r: r["best_on_validation"]["score"]),
                           ("equal_amount", lambda r: r["equal_amount"]["score"])):
            M = {root: [get(N[name(root, s)]) for s in SEEDS] for root in ROOTS}
            row = {"scores": M}
            for ch in ("S", "Bs"):
                dd = [M[ch][i] - M["U"][i] for i in range(3)]
                row[f"{ch}_minus_U"] = {"d": dd, "mean": float(np.mean(dd)), "sd": float(np.std(dd, ddof=1)), "by_the_rule_of_one_reading": rule(dd, FLOOR[t])}
            T[label] = row
            print(f"  {label}: " + "; ".join(f"{root} {[round(x, 4) for x in M[root]]}" for root in ROOTS) + " | " +
                  "; ".join(f"{ch}-U {row[f'{ch}_minus_U']['mean']:+.4f} (sd {row[f'{ch}_minus_U']['sd']:.4f}; {[round(x, 4) for x in row[f'{ch}_minus_U']['d']]}) {row[f'{ch}_minus_U']['by_the_rule_of_one_reading']}" for ch in ("S", "Bs")))
        T["thresholds_best_on_validation"] = {root: [N[name(root, s)]["best_on_validation"]["threshold"] for s in SEEDS] for root in ROOTS}
        T["thresholds_equal_amount"] = {root: [N[name(root, s)]["equal_amount"]["threshold"] for s in SEEDS] for root in ROOTS}
        print("  thresholds best on validation", T["thresholds_best_on_validation"], "equal amount", T["thresholds_equal_amount"])
        refs = sorted(n for n in N if n.startswith("reference__"))
        T["reference"] = {n: {"reading_1": N[n]["primary_1"], "reading_2": N[n]["primary_2"], "best_on_validation": N[n]["best_on_validation"], "equal_amount": [N[n]["equal_amount"]["threshold"], N[n]["equal_amount"]["score"]],
                              "threshold_1": N[n]["threshold_1_record"], "threshold_2": N[n]["threshold_2_mine"]} for n in refs}
        print("  existing set:", {n.split("__")[-1]: {k: (round(v, 4) if isinstance(v, float) else v) for k, v in q.items()} for n, q in T["reference"].items()})
        # ---- the regions
        if "regions" in next(iter(N.values())):
            T["fovea_row_col"] = d["fovea_of_validation_images_row_col"]
            off = [float(np.hypot(v["darkest"][0] - v["middle"][0], v["darkest"][1] - v["middle"][1]) * 3.0 / 304.0) for v in d["fovea_of_validation_images_row_col"].values()]
            T["darkest_place_from_the_middle_mm"] = off
            print("  the darkest place lies", [round(x, 2) for x in off], "mm from the middle of the validation images")
            T["regions"] = {}
            for combo in next(iter(N.values()))["regions"]:
                for region in ("ring_0.6_to_1.4_mm", "inside_0.6_mm", "outside_1.4_mm"):
                    M = {root: [N[name(root, s)]["regions"][combo][region]["mean"] for s in SEEDS] for root in ROOTS}
                    lab = N[name("U", 0)]["regions"][combo][region]
                    share = float(np.sum(lab["label_pixels"]) / max(np.sum(lab["label_pixels_all"]), 1))
                    row = {"scores": M, "share_of_the_label_in_the_region": share, "images_with_a_score": lab["images_with_a_score"]}
                    ok = all(x is not None for root in ROOTS for x in M[root])
                    for ch in ("S", "Bs"):
                        if ok:
                            dd = [M[ch][i] - M["U"][i] for i in range(3)]
                            row[f"{ch}_minus_U"] = {"d": dd, "mean": float(np.mean(dd)), "sd": float(np.std(dd, ddof=1)), "by_the_rule_of_one_reading": rule(dd, FLOOR[t])}
                    T["regions"][f"{combo}__{region}"] = row
                    if ok:
                        print(f"  {combo} {region} (label share {share:.2f}, images with a score {lab['images_with_a_score']}): " + "; ".join(f"{root} {[round(x, 4) for x in M[root]]}" for root in ROOTS) + " | " +
                              "; ".join(f"{ch}-U {row[f'{ch}_minus_U']['mean']:+.4f} (sd {row[f'{ch}_minus_U']['sd']:.4f}) {row[f'{ch}_minus_U']['by_the_rule_of_one_reading']}" for ch in ("S", "Bs")))
                    else:
                        print(f"  {combo} {region} (label share {share:.2f}, images with a score {lab['images_with_a_score']}): no score in some network: {M}")
        out[t] = T
    prev = json.loads((V / "work" / "v_regions.json").read_text()) if (V / "work" / "v_regions.json").exists() else {}
    prev.update(out)
    (V / "work" / "v_regions.json").write_text(json.dumps(prev, indent=1))


if __name__ == "__main__":
    main()

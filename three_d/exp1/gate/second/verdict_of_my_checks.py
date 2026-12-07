"""The second gate's own reading of C1 to C4 on the scans that it made (eye 6006, scans 0
to 5, five families; and the two scans with r = 0), by the bounds of addendum 1, B.6 and
E.3, and addendum 2, 8.4 and 8.5. Reads the rows that volumes/run_checks.py wrote.

    verdict_of_my_checks.py ROWS_EYE_6006 ROWS_R0 [ROWS_R0 ...] OUT_JSON
"""

from __future__ import annotations

import json
import sys

BOUNDS = {"C1": 0.95, "C2a": 0.85, "C2b": 0.5, "C2c": 0.10, "C3ii": 0.10, "C4dice": 0.5, "C4lift": 0.05}
FORMED = ("fixed", "random", "held")


def read(row: dict) -> dict:
    c = row["checks"]
    c1 = c["C1"]["largest_correlation_of_grain"]
    a = c["C2"]["largest_rank_correlation_of_neighbours"]
    b = c["C2"]["largest_rank_correlation_three_apart"]
    zones = [(z["zone"], z["mean_over_chain"], z["sd_over_chain"]) for z in c["C2"]["zone_noise"]]
    within = all(abs(m - 1) <= BOUNDS["C2c"] and abs(s - 1) <= BOUNDS["C2c"] for _, m, s in zones)
    asked_c = row["physics"].get("noise_family", "laplace") == "laplace"
    c3 = c["C3"]
    c3i = c3["least_share_found"] >= c3["least_share_asked"]
    c3ii = (not c3["below_the_zones_read"]) or c3["below_the_zones_share_with_noise_exactly_0"] <= BOUNDS["C3ii"]
    c4 = c["C4"]
    return {
        "family": row["family"], "eye": row["eye"], "q": row["q"],
        "instrument_seed": row["instrument_seed"], "generator_seed": row["generator_seed"],
        "C1": c1, "C1_pairs": c["C1"]["pairs_read"], "C1_passes": c1 is None or c1 <= BOUNDS["C1"],
        "C1_v2_wording": c["C1"]["largest_correlation_of_grain_in_the_wording_of_version_2"],
        "C1_of_T": c["C1"]["largest_correlation_of_tail"],
        "C2a": a, "C2a_pairs": c["C2"]["pairs_of_neighbours_read"], "C2a_passes": a is None or a <= BOUNDS["C2a"],
        "C2b": b, "C2b_pairs": c["C2"]["pairs_three_apart_read"], "C2b_passes": b is None or b <= BOUNDS["C2b"],
        "C2c": zones, "C2c_within": within, "C2c_asked": asked_c,
        "C2_passes": (a is None or a <= BOUNDS["C2a"]) and (b is None or b <= BOUNDS["C2b"]) and (within or not asked_c),
        "C3i": [c3["least_share_found"], c3["least_share_asked"]], "C3i_passes": c3i,
        "C3ii": c3["below_the_zones_share_with_noise_exactly_0"], "C3ii_voxels": c3["voxels_below_the_zones"], "C3ii_passes": c3ii,
        "C3_passes": c3i and c3ii,
        "C4_dice": c4["dice_of_the_rule_on_the_tail_label"], "C4_lift": c4["lift_of_l"],
        "C4_passes": c4["dice_of_the_rule_on_the_tail_label"] < BOUNDS["C4dice"] and c4["lift_of_l"] < BOUNDS["C4lift"],
        "no_piece": row["counts"]["share_of_gathered_signal_in_sources_without_a_piece"],
        "byte_0": row["counts"]["voxels_of_byte_0"],
        "volume_sha256": row["digests"]["volume"],
        "makers_own_verdict": row["passes"],
        "r": row["physics"].get("noise_r"), "p": row["physics"].get("noise_p"), "G": row["physics"].get("G_um"),
    }


def main() -> None:
    *paths, out = sys.argv[1:]
    rows = [read(row) for path in paths for row in json.load(open(path))]
    faults = []
    for r in rows:
        mine = {"C1": r["C1_passes"], "C2": r["C2_passes"], "C3": r["C3_passes"], "C4": r["C4_passes"]}
        if mine != r["makers_own_verdict"]:
            faults.append(f"my reading and the maker's differ: {r['family']} eye {r['eye']} q {r['q']}: {mine} against {r['makers_own_verdict']}")
        if r["family"] in FORMED:
            if not all(mine.values()):
                faults.append(f"a formed scan fails: {r['family']} eye {r['eye']} q {r['q']}: {mine}")
            if r["eye"] == 6006 and not (r["C1_pairs"] >= 1 and r["C2a_pairs"] >= 1 and r["C2b_pairs"] >= 1):
                faults.append(f"a check read no pair: {r['family']} q {r['q']}")
        elif r["family"] == "as_built":
            if mine["C1"] or mine["C2"] or r["C3ii_passes"] or mine["C4"]:
                faults.append(f"as built passes a check: q {r['q']}: {mine}, C3 (ii) {r['C3ii_passes']}")
    def span(values):
        values = [v for v in values if v is not None]
        return [round(min(values), 4), round(max(values), 4)] if values else None
    summary = {}
    for family in ("fixed", "random", "held", "as_built", "random_notail"):
        of = [r for r in rows if r["family"] == family and r["eye"] == 6006]
        summary[family] = {
            "scans": len(of),
            "C1": span([r["C1"] for r in of]), "C1_pairs": span([r["C1_pairs"] for r in of]),
            "C2a": span([r["C2a"] for r in of]), "C2a_pairs": span([r["C2a_pairs"] for r in of]),
            "C2b": span([r["C2b"] for r in of]), "C2b_pairs": span([r["C2b_pairs"] for r in of]),
            "C2c_inner_mean": span([z[1] for r in of for z in r["C2c"] if z[0] == 0]),
            "C2c_outer_mean": span([z[1] for r in of for z in r["C2c"] if z[0] == 1]),
            "C2c_inner_sd": span([z[2] for r in of for z in r["C2c"] if z[0] == 0]),
            "C2c_outer_sd": span([z[2] for r in of for z in r["C2c"] if z[0] == 1]),
            "C3i_least_found_over_asked": span([r["C3i"][0] / r["C3i"][1] for r in of]),
            "C3ii": span([r["C3ii"] for r in of]),
            "C4_dice": span([r["C4_dice"] for r in of]), "C4_lift_largest": round(max(r["C4_lift"] for r in of), 4),
            "share_of_signal_in_sources_without_a_piece": span([r["no_piece"] for r in of]),
            "passes": {name: [r[name + "_passes"] for r in of] for name in ("C1", "C2", "C3", "C4")},
            "C3ii_passes": [r["C3ii_passes"] for r in of],
        }
    found = {"bounds": BOUNDS, "faults": faults, "as_the_addenda_ask": not faults, "by_family_on_eye_6006": summary,
             "scans_with_r_0": [r for r in rows if r["eye"] != 6006], "rows": rows}
    json.dump(found, open(out, "w"), indent=1)
    print("as the addenda ask:", not faults, "| faults:", faults)
    for family, s in summary.items():
        print(family, {k: v for k, v in s.items() if k not in ("passes",)})
        print("   passes:", {k: (all(v), sum(v)) for k, v in s["passes"].items()}, "C3 (ii):", sum(s["C3ii_passes"]), "of", len(s["C3ii_passes"]))
    for r in rows:
        if r["eye"] != 6006:
            print("r = 0:", r["family"], "eye", r["eye"], "q", r["q"], "seed", r["instrument_seed"], "r", r["r"], "C1", r["C1"], r["C1_pairs"], "C2a", r["C2a"], r["C2a_pairs"], "C2b", r["C2b"], r["C2b_pairs"], "C2c", r["C2c"], "asked", r["C2c_asked"], "C3i", r["C3i"], "C3ii", r["C3ii"], "C4", r["C4_dice"], r["C4_lift"], {n: r[n + "_passes"] for n in ("C1", "C2", "C3", "C4")})


if __name__ == "__main__":
    main()

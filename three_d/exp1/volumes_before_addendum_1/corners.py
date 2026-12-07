"""The checks C1 to C4 at corners of the random family's ranges: each number of a scan is
set to an end of its range instead of being drawn (a copy of the table in memory; the table
file is not changed). Simulated eye only; the seeds are the protocol's for q.

Usage: corners.py OUT_JSON EYE Q
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import checks  # noqa: E402
import joined  # noqa: E402
import volumes  # noqa: E402

NETWORKS = HERE.parents[2] / "octa" / "round3" / "combined" / "networks"


def main(out: str, number: int, q: int) -> None:
    eye = volumes.open_eye(NETWORKS / f"eye{number}_3mm_fovea")
    truth = joined.truth_of(eye)
    table = volumes.numbers()
    draws = table["draws"]
    low = {name: draws[name]["range"][0] for name in ("W_um", "G_um", "m", "D_um", "f")}
    high = {name: draws[name]["range"][1] for name in ("W_um", "G_um", "m", "D_um", "f")}
    corners = {
        "grain long, no fading, wide, strong tail, weak noise, sum": dict(
            G_um=high["G_um"],
            no_fade=True,
            D_um=None,
            W_um=high["W_um"],
            m=high["m"],
            f=low["f"],
            composition="sum",
        ),
        "grain long, no fading, narrow, strong tail, weak noise, max": dict(
            G_um=high["G_um"],
            no_fade=True,
            D_um=None,
            W_um=low["W_um"],
            m=high["m"],
            f=low["f"],
            composition="max",
        ),
        "grain long, long fading, wide, weak tail, strong noise, max": dict(
            G_um=high["G_um"],
            no_fade=False,
            D_um=high["D_um"],
            W_um=high["W_um"],
            m=low["m"],
            f=high["f"],
            composition="max",
        ),
        "grain short, short fading, wide, strong tail, weak noise, sum": dict(
            G_um=low["G_um"],
            no_fade=False,
            D_um=low["D_um"],
            W_um=high["W_um"],
            m=high["m"],
            f=low["f"],
            composition="sum",
        ),
        "grain long, short fading, narrow, strong tail, weak noise, max": dict(
            G_um=high["G_um"],
            no_fade=False,
            D_um=low["D_um"],
            W_um=low["W_um"],
            m=high["m"],
            f=low["f"],
            composition="max",
        ),
    }
    rows = []
    for name, numbers_of_corner in corners.items():
        for family in ("random", "held"):
            changed = copy.deepcopy(table)
            for key, value in numbers_of_corner.items():
                if family == "held" and key in ("no_fade", "D_um", "composition"):
                    continue
                changed["families"][family][key] = value
            at_corner = volumes.Eye(eye.field, eye.prefix, eye.scene, changed, eye.kept)
            made = volumes.scan(at_corner, family, q)
            found = checks.run(made, truth["klass"])
            row = {
                "script": "volumes/corners.py",
                "eye": number,
                "q": q,
                "family": family,
                "corner": name,
                "numbers": {
                    k: made.physics[k]
                    for k in ("W_um", "G_um", "m", "D_um", "f", "composition")
                },
                "passes": found["passes"],
                "C1_largest_correlation_of_grain": found["C1"][
                    "largest_correlation_of_grain"
                ],
                "C1_largest_correlation_of_tail": found["C1"]["largest_correlation_of_tail"],
                "C2_largest_rank_correlation": found["C2"][
                    "largest_rank_correlation_of_neighbours"
                ],
                "C2_zone_noise": [
                    [round(z["mean_over_chain"], 4), round(z["sd_over_chain"], 4)]
                    for z in found["C2"]["zone_noise"]
                ],
                "C3_least_share": found["C3"]["least_share_found"],
                "C3_asked": found["C3"]["least_share_asked"],
                "C4_dice_on_tail": found["C4"]["dice_of_the_rule_on_the_tail_label"],
                "C4_lift_of_l": found["C4"]["lift_of_l"],
                "C4_l_of_the_best_threshold": found["C4"]["l_of_the_best_threshold"],
            }
            rows.append(row)
            print(
                json.dumps({k: v for k, v in row.items() if k not in ("script",)}), flush=True
            )
            with open(out, "w") as handle:
                json.dump(rows, handle, indent=1)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))

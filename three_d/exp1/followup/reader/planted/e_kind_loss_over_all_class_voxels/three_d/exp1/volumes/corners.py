"""The checks C1 to C4 at corners of the ranges that addendum 1 fixed: each number of a
scan is set to an end of its range instead of being drawn (a copy of the table in memory;
the table file is not changed). Simulated eye only, never a test eye; the seeds are the
protocol's for q.

Usage: corners.py OUT_JSON EYE Q

The corners hold every new end: W 40 um, G 40 um, m 0.3 and 1.8, c 7.5 and 100 um, D 3,000
um and none, r 0.9 with p 1 and with p 1.75, and r 0. The held family has its own ranges
of W and m; G, f, r and p are shared. Of C4 the Dice of the rule on the tail label and
what the rule adds to the L of a threshold are written, not the L of the threshold.
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import checks  # noqa: E402
import joined  # noqa: E402
import trial_eyes  # noqa: E402
import volumes  # noqa: E402

NUMBERS = ("W_um", "G_um", "m", "c_um", "D_um", "f", "composition", "noise_r", "noise_p")


def corners_of(table: dict[str, Any]) -> list[tuple[str, str, dict[str, Any]]]:
    """Every corner as (family, name, the numbers that are set), from the ranges of the
    table."""
    draws = table["draws"]

    def end(name: str, which: int, family: str = "random") -> Any:
        span = draws[name]["range"]
        return (span[family] if isinstance(span, dict) else span)[which]

    low = {name: end(name, 0) for name in ("W_um", "G_um", "m", "D_um", "f", "c_um")}
    high = {name: end(name, 1) for name in ("W_um", "G_um", "m", "D_um", "f", "c_um")}
    r_high, p_low, p_high = end("noise_r", 1), end("noise_p", 0), end("noise_p", 1)
    no_fade = dict(no_fade=True, D_um=None)

    def fade(length: float) -> dict[str, Any]:
        return dict(no_fade=False, D_um=length)

    def alike(r: float, p: float) -> dict[str, Any]:
        return dict(noise_anew=False, noise_r=r, noise_p=p)

    anew = dict(noise_anew=True)
    random = [
        (
            "wide, long grain, strong tail under small vessels, no fading, weak noise alike"
            " with p 1, sum",
            dict(W_um=high["W_um"], G_um=high["G_um"], m=high["m"], c_um=low["c_um"])
            | no_fade
            | dict(f=low["f"], composition="sum")
            | alike(r_high, p_low),
        ),
        (
            "wide, long grain, strong tail under small vessels, no fading, weak noise alike"
            " with p 1.75, largest value",
            dict(W_um=high["W_um"], G_um=high["G_um"], m=high["m"], c_um=low["c_um"])
            | no_fade
            | dict(f=low["f"], composition="max")
            | alike(r_high, p_high),
        ),
        (
            "narrow, long grain, strong tail under small vessels, no fading, weak noise"
            " anew, sum",
            dict(W_um=low["W_um"], G_um=high["G_um"], m=high["m"], c_um=low["c_um"])
            | no_fade
            | dict(f=low["f"], composition="sum")
            | anew,
        ),
        (
            "narrow, long grain, strong tail by calibre, longest fading, weak noise anew,"
            " largest value",
            dict(W_um=low["W_um"], G_um=high["G_um"], m=high["m"], c_um=high["c_um"])
            | fade(high["D_um"])
            | dict(f=low["f"], composition="max")
            | anew,
        ),
        (
            "wide, long grain, weak tail by calibre, longest fading, strong noise alike"
            " with p 1.75, largest value",
            dict(W_um=high["W_um"], G_um=high["G_um"], m=low["m"], c_um=high["c_um"])
            | fade(high["D_um"])
            | dict(f=high["f"], composition="max")
            | alike(r_high, p_high),
        ),
        (
            "wide, long grain, weak tail under small vessels, longest fading, noise anew,"
            " largest value",
            dict(W_um=high["W_um"], G_um=high["G_um"], m=low["m"], c_um=low["c_um"])
            | fade(high["D_um"])
            | dict(f=1.0, composition="max")
            | anew,
        ),
        (
            "wide, short grain, weak tail under small vessels, shortest fading, strong noise"
            " alike with p 1, sum",
            dict(W_um=high["W_um"], G_um=low["G_um"], m=low["m"], c_um=low["c_um"])
            | fade(low["D_um"])
            | dict(f=high["f"], composition="sum")
            | alike(r_high, p_low),
        ),
        (
            "narrow, short grain, strong tail by calibre, no fading, strong noise alike"
            " with p 1.75, sum",
            dict(W_um=low["W_um"], G_um=low["G_um"], m=high["m"], c_um=high["c_um"])
            | no_fade
            | dict(f=high["f"], composition="sum")
            | alike(r_high, p_high),
        ),
    ]
    held_low = {name: end(name, 0, "held") for name in ("W_um", "m")}
    held_high = {name: end(name, 1, "held") for name in ("W_um", "m")}
    held = [
        (
            "wide, long grain, strong tail, weak noise alike with p 1",
            dict(W_um=held_high["W_um"], G_um=high["G_um"], m=held_high["m"], f=low["f"])
            | alike(r_high, p_low),
        ),
        (
            "narrow, long grain, strong tail, weak noise alike with p 1.75",
            dict(W_um=held_low["W_um"], G_um=high["G_um"], m=held_high["m"], f=low["f"])
            | alike(r_high, p_high),
        ),
        (
            "wide, long grain, weak tail, strong noise anew",
            dict(W_um=held_high["W_um"], G_um=high["G_um"], m=held_low["m"], f=high["f"])
            | anew,
        ),
        (
            "narrow, short grain, weak tail, strong noise alike with p 1.75",
            dict(W_um=held_low["W_um"], G_um=low["G_um"], m=held_low["m"], f=high["f"])
            | alike(r_high, p_high),
        ),
    ]
    return [("random", name, numbers) for name, numbers in random] + [
        ("held", name, numbers) for name, numbers in held
    ]


def main(out: str, number: int, q: int) -> None:
    eye = volumes.open_eye(trial_eyes.prefix_of(number))
    truth = joined.truth_of(eye)
    table = volumes.numbers()
    rows = []
    for family, name, numbers_of_corner in corners_of(table):
        changed = copy.deepcopy(table)
        changed["families"][family].update(numbers_of_corner)
        at_corner = volumes.Eye(eye.field, eye.prefix, eye.scene, changed, eye.kept)
        made = volumes.scan(at_corner, family, q)
        found = checks.run(made, truth["klass"])
        c1, c2, c3, c4 = (found[check] for check in ("C1", "C2", "C3", "C4"))
        row = {
            "script": "volumes/corners.py",
            "eye": number,
            "q": q,
            "instrument_seed": made.physics["instrument_seed"],
            "generator_seed": made.physics["generator_seed"],
            "family": family,
            "corner": name,
            "numbers": {k: made.physics[k] for k in NUMBERS},
            "passes": found["passes"],
            "passes_by_part": {
                "C2a": c2["passes_a"],
                "C2b": c2["passes_b"],
                "C2c": c2["passes_c"],
                "C3i": c3["passes_i"],
                "C3ii": c3["passes_ii"],
            },
            "C1_largest_correlation_of_grain": c1["largest_correlation_of_grain"],
            "C1_in_the_wording_of_version_2": c1[
                "largest_correlation_of_grain_in_the_wording_of_version_2"
            ],
            "C1_largest_correlation_of_tail": c1["largest_correlation_of_tail"],
            "C2a_largest_rank_correlation_of_neighbours": c2[
                "largest_rank_correlation_of_neighbours"
            ],
            "C2b_largest_rank_correlation_three_apart": c2[
                "largest_rank_correlation_three_apart"
            ],
            "C2_pairs_read": [c2["pairs_of_neighbours_read"], c2["pairs_three_apart_read"]],
            "C2c_zone_noise_mean_and_sd_over_the_chains": [
                [round(z["mean_over_chain"], 4), round(z["sd_over_chain"], 4)]
                for z in c2["zone_noise"]
            ],
            "C2c_asked": c2["zone_noise_asked"],
            "C3i_least_share": c3["least_share_found"],
            "C3i_asked": c3["least_share_asked"],
            "C3ii_share_below_the_zones_with_noise_exactly_0": c3[
                "below_the_zones_share_with_noise_exactly_0"
            ],
            "C4_dice_on_tail": c4["dice_of_the_rule_on_the_tail_label"],
            "C4_lift_of_l": c4["lift_of_l"],
            "share_of_voxels_with_the_tail_label": made.counts["voxels_with_tail_label"]
            / made.tail_label.size,
            "share_of_bytes_0": made.counts["voxels_of_byte_0"] / made.volume.size,
            "digests": volumes.digests(made),
        }
        rows.append(row)
        print(json.dumps({k: v for k, v in row.items() if k not in ("script", "digests")}))
        sys.stdout.flush()
        with open(out, "w") as handle:
            json.dump(rows, handle, indent=1)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))

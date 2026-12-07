"""Run the checks C1 to C4 on scans of simulated eyes in every family, as addendum 1 of
the protocol restates them (its B.6), and measure how far the projection of each volume
lies from the instrument's picture of the same scan.

Usage: run_checks.py OUT_JSON EYE[,EYE...] Q[,Q...] [FAMILY[,FAMILY...]]

Simulated prototype networks only (octa/round3/combined/networks, read through
scene.legacy_network; flow not solved), and never a test eye. Nothing real is read and
nothing is trained. The seeds are those of the protocol: the instrument's seed
100 e + q, and numpy.random.default_rng([e, q, family, stream]).

Of C4 the file holds the Dice of the rule on the tail label and what the rule adds to
the L of a threshold. The L of the threshold itself is a score of a method on an eye
and is not written.
"""

from __future__ import annotations

import json
import resource
import sys
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import checks  # noqa: E402
import joined  # noqa: E402
import trial_eyes  # noqa: E402
import volumes  # noqa: E402

SCORES_OF_A_METHOD = ("l_of_the_best_threshold", "l_of_the_best_threshold_with_the_rule")


def peak_mb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)


def short(found: dict[str, Any]) -> dict[str, Any]:
    """The numbers of the four checks: of C1 and C2 the rows per pair of samples as short
    lists, of C4 no L of a threshold."""
    c1, c2, c3, c4 = (found[name] for name in ("C1", "C2", "C3", "C4"))
    return {
        "C1": {
            **{name: value for name, value in c1.items() if name not in ("check", "pairs")},
            "correlation_of_grain_by_pair": [
                [row["samples"][0], round(row["correlation_of_grain"], 4)]
                for row in c1["pairs"]
                if row.get("correlation_of_grain") is not None
            ],
        },
        "C2": {
            **{name: value for name, value in c2.items() if name not in ("check", "pairs")},
            "zone_noise": [
                {k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items()}
                for row in c2["zone_noise"]
            ],
            "rank_correlation_by_pair": [
                [row["zone"], row["samples"][0], row["samples"][1], row["a_scans"]]
                + [round(row["rank_correlation"], 4)]
                for row in c2["pairs"]
                if row.get("rank_correlation") is not None
            ],
        },
        "C3": {name: value for name, value in c3.items() if name != "check"},
        "C4": {
            **{
                name: value
                for name, value in c4.items()
                if name not in ("check", "forms") + SCORES_OF_A_METHOD
            },
            "forms": [
                {k: v for k, v in form.items() if k not in SCORES_OF_A_METHOD}
                for form in c4["forms"]
            ],
        },
    }


def main(out: str, eyes: list[int], scans: list[int], families: list[str]) -> None:
    rows = []
    for number in eyes:
        started = time.time()
        eye = volumes.open_eye(trial_eyes.prefix_of(number))
        opened = round(time.time() - started, 2)
        started = time.time()
        truth = joined.truth_of(eye)
        truth_s = round(time.time() - started, 2)
        for q in scans:
            started = time.time()
            of_cells = volumes.cells_against_the_chain(eye, q)
            of_cells["seconds"] = round(time.time() - started, 2)
            for family in families:
                made = volumes.scan(eye, family, q)
                started = time.time()
                found = checks.run(made, truth["klass"])
                row = {
                    "script": "volumes/run_checks.py",
                    "eye": number,
                    "network": f"eye{number}_3mm_fovea (prototype, scene.legacy_network)",
                    "q": q,
                    "family": family,
                    "instrument_seed": made.physics["instrument_seed"],
                    "generator_seed": made.physics["generator_seed"],
                    "physics": made.physics,
                    "counts": made.counts,
                    "passes": found["passes"],
                    "passes_by_part": {
                        "C2a": found["C2"]["passes_a"],
                        "C2b": found["C2"]["passes_b"],
                        "C2c": found["C2"]["passes_c"],
                        "C3i": found["C3"]["passes_i"],
                        "C3ii": found["C3"]["passes_ii"],
                    },
                    "checks": short(found),
                    "projection_against_the_picture": volumes.projection_against_the_picture(
                        made, eye
                    ),
                    "digests": volumes.digests(made),
                    "cells_against_the_chain": of_cells,
                    "seconds_scan": made.seconds,
                    "seconds_checks": round(time.time() - started, 2),
                    "seconds_open_eye": opened,
                    "seconds_truth": truth_s,
                    "peak_mb_so_far": peak_mb(),
                }
                rows.append(row)
                c = row["checks"]

                def said(value: float | None, form: str = "%.3f") -> str:
                    return "none" if value is None else form % value

                print(
                    number,
                    q,
                    family,
                    "".join(
                        name + ("+" if passed else "-")
                        for name, passed in {**row["passes"], **row["passes_by_part"]}.items()
                    ),
                    "C1",
                    said(c["C1"]["largest_correlation_of_grain"], "%.4f"),
                    "(v2 wording",
                    said(c["C1"]["largest_correlation_of_grain_in_the_wording_of_version_2"])
                    + ", T",
                    said(c["C1"]["largest_correlation_of_tail"]) + ")",
                    "C2 a",
                    said(c["C2"]["largest_rank_correlation_of_neighbours"]),
                    "b",
                    said(c["C2"]["largest_rank_correlation_three_apart"]),
                    "c",
                    [
                        (z["mean_over_chain"], z["sd_over_chain"])
                        for z in c["C2"]["zone_noise"]
                    ],
                    "C3 i %.3f/%.3f"
                    % (c["C3"]["least_share_found"], c["C3"]["least_share_asked"]),
                    "ii",
                    said(c["C3"]["below_the_zones_share_with_noise_exactly_0"]),
                    "C4 dice %.3f lift %+.3f"
                    % (c["C4"]["dice_of_the_rule_on_the_tail_label"], c["C4"]["lift_of_l"]),
                    "s",
                    made.seconds,
                    flush=True,
                )
                with open(out, "w") as handle:
                    json.dump(rows, handle, indent=1)


if __name__ == "__main__":
    asked = sys.argv[4].split(",") if len(sys.argv) > 4 else list(volumes.FAMILIES)
    main(
        sys.argv[1],
        [int(v) for v in sys.argv[2].split(",")],
        [int(v) for v in sys.argv[3].split(",")],
        asked,
    )

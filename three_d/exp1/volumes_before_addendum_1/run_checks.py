"""Run the checks C1 to C4 on scans of simulated eyes in every family, and measure how far
the projection of each volume lies from the instrument's picture of the same scan.

Usage: run_checks.py OUT_JSON EYE[,EYE...] Q[,Q...] [FAMILY[,FAMILY...]]

Simulated prototype networks only (octa/round3/combined/networks, read through
scene.legacy_network; flow not solved). Nothing real is read and nothing is trained. The
seeds are those of the protocol: the instrument's seed 100 e + q, and
numpy.random.default_rng([e, q, family, stream]).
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
import volumes  # noqa: E402

NETWORKS = HERE.parents[2] / "octa" / "round3" / "combined" / "networks"


def peak_mb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)


def short(found: dict[str, Any]) -> dict[str, Any]:
    """The numbers of the four checks without their rows per pair of samples."""
    c1, c2, c3, c4 = (found[name] for name in ("C1", "C2", "C3", "C4"))
    return {
        "C1": {name: value for name, value in c1.items() if name not in ("check", "pairs")},
        "C2": {
            **{name: value for name, value in c2.items() if name not in ("check", "pairs")},
            "zone_noise": [
                {k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items()}
                for row in c2["zone_noise"]
            ],
            "rank_correlation_of_neighbours_by_pair": [
                [row["zone"], row["samples"][0], round(row["rank_correlation"], 4)]
                for row in c2["pairs"]
                if row["samples"][1] - row["samples"][0] == 1 and "rank_correlation" in row
            ],
        },
        "C3": {name: value for name, value in c3.items() if name != "check"},
        "C4": {name: value for name, value in c4.items() if name != "check"},
    }


def main(out: str, eyes: list[int], scans: list[int], families: list[str]) -> None:
    rows = []
    for number in eyes:
        started = time.time()
        eye = volumes.open_eye(NETWORKS / f"eye{number}_3mm_fovea")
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
                print(
                    number,
                    q,
                    family,
                    row["passes"],
                    "C1 %.4f" % (c["C1"]["largest_correlation_of_grain"] or float("nan")),
                    "C2 %.3f"
                    % (c["C2"]["largest_rank_correlation_of_neighbours"] or float("nan")),
                    [
                        (z["zone"], z["mean_over_chain"], z["sd_over_chain"])
                        for z in c["C2"]["zone_noise"]
                    ],
                    "C3 %.3f/%.3f"
                    % (c["C3"]["least_share_found"], c["C3"]["least_share_asked"]),
                    "C4 dice %.3f lift %+.3f"
                    % (c["C4"]["dice_of_the_rule_on_the_tail_label"], c["C4"]["lift_of_l"]),
                    "cells %.1e" % max(of_cells["largest_difference_by_slab"].values()),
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

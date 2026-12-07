"""C1 to C5 on the six scans of eye 6006 in every family of the maker, by the gate's own
functions (``harness/gate.py``) on the maker's ``run_checks.py``; no cache is asked.

    checks_eye_6006.py OUT_DIRECTORY

Simulated prototype eye 6006 (instrument seeds 600600 to 600605, generators
numpy.random.default_rng([6006, q, family number, stream])); no test eye, no PyTorch.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "harness"))
import gate  # noqa: E402
import places  # noqa: E402

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
began = time.time()
rows, failed = gate.rows_of_the_makers_checks(
    out / "checks_eye6006_q0_to_q5.json", places.EYE_THRESHOLD, places.SCANS
)
if rows is None:
    print(json.dumps(failed, indent=1))
    sys.exit(1)
found = gate.verdict_of_the_checks(rows)
found["seconds_C1_to_C4"] = round(time.time() - began, 1)
found["C5"] = gate.step_c5(rows, out, 0)
found["by_scan"] = [
    {
        "family": row["family"],
        "q": row["q"],
        "instrument_seed": row["instrument_seed"],
        "passes": row["passes"],
        "passes_by_part": row["passes_by_part"],
        "pairs_of_samples_read": gate.pairs_read(row),
        "C1": row["checks"]["C1"]["largest_correlation_of_grain"],
        "C2a": row["checks"]["C2"]["largest_rank_correlation_of_neighbours"],
        "C2b": row["checks"]["C2"]["largest_rank_correlation_three_apart"],
        "C2c": [
            [zone["mean_over_chain"], zone["sd_over_chain"]]
            for zone in row["checks"]["C2"]["zone_noise"]
        ],
        "C3i": [
            row["checks"]["C3"]["least_share_found"],
            row["checks"]["C3"]["least_share_asked"],
        ],
        "C3ii": row["checks"]["C3"]["below_the_zones_share_with_noise_exactly_0"],
        "C4_dice_on_the_tail_label": row["checks"]["C4"][
            "dice_of_the_rule_on_the_tail_label"
        ],
        "C4_lift": row["checks"]["C4"]["lift_of_l"],
        "volume_sha256": row["digests"]["volume"],
    }
    for row in rows
]
found["script"] = "followup/hold2/checks_eye_6006.py"
found["written"] = places.utc()
found["seconds"] = round(time.time() - began, 1)
(out / "verdict_eye6006_q0_to_q5.json").write_text(json.dumps(found, indent=1))
print(
    "C1 to C4:",
    "as the gate asks" if found["passes"] else "NOT as the gate asks",
    "| C5:",
    "holds" if found["C5"]["passes"] else "DOES NOT HOLD",
    "|",
    found["scans"],
    "scans,",
    found["seconds"],
    "s",
)

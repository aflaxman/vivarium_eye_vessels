"""Findings 2, 3 and 5 of the reader of the code, made again with the maker's own code.

    reproduce.py OUT_JSON

Instrument's Python; no PyTorch; tube fields 7001 and 7006 of harness/cache_few and the
simulated prototype eyes 6005 and 6006; no test eye. Seeds: instrument seed 100 e + q,
numpy.random.default_rng([e, q, family number, stream]).
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
EXP = HERE.parents[1]
sys.path.insert(0, str(EXP / "harness"))
import places  # noqa: E402
import printed_by_the_maker as printed  # noqa: E402

checks, volumes = printed.checks, printed.volumes
FEW = EXP / "harness" / "cache_few"
found: dict[str, Any] = {"script": "followup/mend/reproduce.py", "written": places.utc()}


def opened(field: int) -> Any:
    return volumes.open_eye(places.network_prefix(printed.not_a_test_eye(field), FEW), field)


# finding 2: part (c) of C2 on two drawn scans of tube fields
found["finding_2"] = []
for field, q in ((7001, 1), (7006, 2)):
    found["finding_2"].append(printed.zone_noise_of_a_scan(opened(field), "random", q))
    print("finding 2", field, q, found["finding_2"][-1]["zone_noise"], flush=True)

# finding 3: C1 at the long end of the grain with a short fade, and the drawn scan
eye = opened(6005)
changed = copy.deepcopy(volumes.numbers())
changed["families"]["random"].update(G_um=40.0, D_um=15.0, no_fade=False, W_um=9.0, m=0.3)
at = volumes.Eye(eye.field, eye.prefix, eye.scene, changed, eye.kept)
found["finding_3"] = []
for name, of, q in (
    ("G 40, D 15, W 9 um, m 0.3 set; the rest as drawn", at, 5),
    ("as drawn", eye, 4),
):
    made = volumes.scan(of, "random", q, with_chain=False)
    c1 = checks.c1(made.tail, made.tail_free, made.flow)
    row = {
        "eye": 6005,
        "q": q,
        "family": "random",
        "numbers": name,
        "instrument_seed": made.physics["instrument_seed"],
        "generator_seed": made.physics["generator_seed"],
        "G_um": made.physics["G_um"],
        "D_um": made.physics["D_um"],
        "W_um": made.physics["W_um"],
        "m": made.physics["m"],
        "C1_largest_correlation_of_grain": c1["largest_correlation_of_grain"],
        "limit": c1["limit"],
        "pairs_read": c1["pairs_read"],
        "passes": c1["passes"],
    }
    found["finding_3"].append(row)
    print("finding 3", row, flush=True)

# finding 5 (1): "the same value to within 2 %", of the voxel's own value or of the larger
eye = opened(6006)
made = volumes.scan(eye, "fixed", 0, with_chain=False)
rule = checks.limits()["C4"]
upper, lower = made.signal[:-1].astype(np.float64), made.signal[1:].astype(np.float64)
label = np.asarray(made.tail_label, dtype=bool)[:-1]
rows = []
for least in rule["least_values_v"]:
    own = checks.same_as_next(made.signal, rule["same_within"], least)[:-1]
    larger = np.abs(lower - upper) <= rule["same_within"] * np.maximum(
        np.abs(upper), np.abs(lower)
    )
    if least > 0:
        larger &= upper > least
    rows.append(
        {
            "least_value_v": least,
            "voxels_marked_of_its_own_value": int(own.sum()),
            "voxels_marked_of_the_larger_of_the_two": int(larger.sum()),
            "dice_on_the_tail_label_of_its_own_value": checks.dice(own, label),
            "dice_on_the_tail_label_of_the_larger_of_the_two": checks.dice(larger, label),
        }
    )
found["finding_5_same_value_within_2_percent"] = {
    "eye": 6006,
    "q": 0,
    "family": "fixed",
    "instrument_seed": made.physics["instrument_seed"],
    "generator_seed": made.physics["generator_seed"],
    "forms": rows,
    "limit_dice": rule["most_dice_on_tail"],
}
print("finding 5", rows, flush=True)
Path(sys.argv[1]).write_text(json.dumps(found, indent=1))

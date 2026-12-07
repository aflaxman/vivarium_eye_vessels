"""Last probe: with the chord ends rounded to 1/256 um, on prototype networks: centre-line
voxels without lumen, lumen that arteries and veins both hold, packed sizes of three arrays.

Usage: probe_last.py OUT_JSON PRESET PREFIX [PREFIX ...]
"""

from __future__ import annotations

import json
import sys
import time
from typing import Any

import numpy as np

sys.path.insert(0, sys.argv[0].rsplit("/", 1)[0])
import probe_rule as pr  # noqa: E402

tb = pr.tb


def units_over_field(truth: Any) -> int:
    inside = tb.in_field(truth)
    return int(np.rint(truth.height_um[inside] * pr.UNIT).astype(np.int64).sum())


def one(prefix: str, preset: str) -> dict[str, Any]:
    made = pr.read_scene(prefix, preset)
    tubes, plane = tb.of_scene(made, 4)
    pr.ROUND["on"] = True
    truth = tb.draw(tubes, plane)
    grid = tb.model_grid(truth, made)
    units = np.rint(grid["lumen"].astype(np.float64) * pr.CELL_UNITS).astype(np.int64)
    classes = grid["classes"].astype(np.int64)
    kinds = np.zeros(classes.shape, dtype=np.uint8)
    beds = np.zeros(classes.shape, dtype=np.uint8)
    for kind in range(3):
        for bed in range(5):
            has = (classes >> (kind * 5 + bed)) & 1
            kinds |= (has << kind).astype(np.uint8)
            beds |= (has << bed).astype(np.uint8)
    found: dict[str, Any] = {
        "network": prefix.rsplit("/", 1)[-1],
        "preset": preset,
        "voxels_with_lumen": int((units > 0).sum()),
        "centreline_voxels": int((grid["line"] >= 0).sum()),
        "centreline_voxels_without_lumen": int(((grid["line"] >= 0) & (units == 0)).sum()),
        "voxels_with_two_kinds": int((np.bitwise_count(kinds) > 1).sum()),
        "voxels_with_an_artery_and_a_vein": int(((kinds & 3) == 3).sum()),
        "voxels_with_two_beds": int((np.bitwise_count(beds) > 1).sum()),
        "packed_bytes": {
            "kinds_uint8": pr.packed(kinds),
            "beds_uint8": pr.packed(beds),
            "calibre_um_float32": pr.packed(grid["calibre_um"]),
        },
    }
    del grid
    total = units_over_field(truth)
    del truth
    kind = tubes.kind
    alone = {}
    for name, chosen in (
        ("arteries", kind == 1),
        ("veins", kind == 2),
        ("arteries_and_veins", (kind == 1) | (kind == 2)),
        ("capillaries", kind == 3),
    ):
        alone[name] = units_over_field(tb.draw(tubes, plane, chosen=chosen, lines=False))
    both = alone["arteries"] + alone["veins"] - alone["arteries_and_veins"]
    found["units_over_the_field"] = {"all_pieces": total, **alone}
    found["units_that_arteries_and_veins_both_hold"] = int(both)
    found["of_the_lumen_of_arteries_and_veins"] = both / alone["arteries_and_veins"]
    found["units_that_capillaries_share_with_arteries_or_veins"] = int(
        alone["capillaries"] + alone["arteries_and_veins"] - total
    )
    um3 = plane.fine_um**2 / pr.UNIT
    found["um3_that_arteries_and_veins_both_hold"] = both * um3
    return found


if __name__ == "__main__":
    out, preset = sys.argv[1], sys.argv[2]
    result = {
        "eyes": [one(prefix, preset) for prefix in sys.argv[3:]],
        "script": "design_rule/probe_last.py",
        "made_utc": time.strftime("%Y-%m-%d %H:%M", time.gmtime()),
    }
    json.dump(result, open(out, "w"), indent=1)
    print(json.dumps(result, indent=1))

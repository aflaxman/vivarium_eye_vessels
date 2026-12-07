"""Two counts from the tables of simulated prototype networks (3 mm fields, field and
margin): how much capillary is thinner than a fine column of each preset's grid, and what
the description holds about crossings. Numbers only; nothing real is read.

Usage: probe_thin_and_crossings.py NETWORKS_DIR OUT_JSON EYE [EYE ...]

A fine column is a quarter of an A-scan. A level tube that runs midway between two rows
of column centres has no column centre under its lumen when its diameter is below the
side of a fine column: the scratch truth then finds no lumen for it (its README, "How a
tube is drawn"), only a centre line.
"""

from __future__ import annotations

import json
import sys
from typing import Any

import numpy as np
import pandas as pd

from vivarium_eye_vessels.octa import presets


def main() -> None:
    networks, out = sys.argv[1:3]
    fine_um = {
        name: 1000.0 * float(p.field_mm) / int(p.a_scans) / 4.0
        for name, p in presets.PRESETS.items()
    }
    result: dict[str, Any] = {
        "script": "scope_truth/probe_thin_and_crossings.py",
        "fine_column_um_by_preset": {name: round(v, 4) for name, v in fine_um.items()},
        "a_scan_um_by_preset": {name: round(4.0 * v, 4) for name, v in fine_um.items()},
        "eyes": {},
    }
    for eye in sys.argv[3:]:
        prefix = f"{networks}/eye{eye}_3mm_fovea"
        nodes = pd.read_parquet(prefix + "_nodes.parquet")
        segments = pd.read_parquet(prefix + "_segments.parquet")
        meta = json.load(open(prefix + ".json"))
        place = nodes[["x", "y", "depth"]].to_numpy(dtype=np.float64)
        a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
        long = np.linalg.norm(place[a] - place[b], axis=1)
        wide = 2000.0 * segments["radius"].to_numpy(dtype=np.float64)
        capillary = segments["kind"].to_numpy() == 3
        drop = np.abs(place[a, 2] - place[b, 2])
        with np.errstate(all="ignore"):
            steep = np.where(long > 0, drop / long, 0.0)
        found: dict[str, Any] = {
            "pieces": int(len(a)),
            "capillary_mm": round(float(long[capillary].sum()), 2),
            "capillary_lumen_um_percentiles_1_5_50_95_99": [
                round(float(v), 3) for v in np.percentile(wide[capillary], [1, 5, 50, 95, 99])
            ],
            "thinnest_lumen_um": round(float(wide.min()), 3),
            "share_of_capillary_length_thinner_than_a_fine_column": {
                name: round(
                    float(long[capillary & (wide < v)].sum() / long[capillary].sum()), 5
                )
                for name, v in fine_um.items()
            },
            "piece_length_um_percentiles_50_95_and_longest": [
                round(1000.0 * float(v), 2)
                for v in (*np.percentile(long, [50, 95]), long.max())
            ],
            "share_of_length_steeper_than_45_degrees_by_bed": {
                str(bed): round(
                    float(
                        long[
                            (segments["bed"].to_numpy() == bed) & (steep > np.sqrt(0.5))
                        ].sum()
                        / max(float(long[segments["bed"].to_numpy() == bed].sum()), 1e-300)
                    ),
                    4,
                )
                for bed in range(5)
            },
        }
        crossings = meta.get("crossings")
        if isinstance(crossings, list):
            found["crossings"] = {
                "entries": len(crossings),
                "keys_of_an_entry": sorted(crossings[0]) if crossings else [],
                "artery_on_top": int(sum(bool(c.get("artery_on_top")) for c in crossings)),
            }
        else:
            found["crossings"] = {"kind_of_the_entry": type(crossings).__name__}
        field = meta.get("field")
        found["field"] = field if isinstance(field, dict) else None
        result["eyes"][eye] = found
        print(eye, json.dumps(found), flush=True)
    json.dump(result, open(out, "w"), indent=1)
    print(json.dumps(result["fine_column_um_by_preset"]))


if __name__ == "__main__":
    main()

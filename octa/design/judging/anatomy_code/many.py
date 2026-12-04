"""The measurements of the macula on eight eyes per design (seeds 2001, 57 and 1 to 6), so that a
number of the table is not the accident of one eye: the beds at 2 mm nasal, the avascular zone
and the densities about it, depth at 1 mm temporal, wiring and flow in the parafoveal ring.

many.py [DESIGN ...]     writes anatomy_work/many.json (every number per eye) and
                          anatomy_work/many_summary.json (mean, SD, least, largest over the eyes)
"""

from __future__ import annotations

import json
import sys
import time

import numpy as np

import design_layers
import m1_beds_2mm_nasal as m1
import m24_fovea as m24
import m3_depth as m3
import m57_wiring_flow as m57
import netlib as nl
from paths import DESIGNS, EIGHT_EYES, WORK


def flat(o, prefix=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from flat(v, f"{prefix}{k} / ")
    elif isinstance(o, (int, float)) and not isinstance(o, bool) and o is not None and np.isfinite(o):
        yield prefix[:-3], float(o)


def main() -> None:
    path = WORK / "many.json"
    result = json.loads(path.read_text()) if path.exists() else {}
    for design in [a for a in sys.argv[1:] if a in DESIGNS] or DESIGNS:
        result.setdefault(design, {})
        for seed, name in EIGHT_EYES.items():
            start = time.time()
            net = nl.load(design, name)
            bounds = design_layers.boundaries(design, name)
            p = nl.pieces(net)
            row = {
                "network": name,
                "beds_2mm_nasal_0.64mm": m1.measure(net, 0.64, bounds),
                "beds_2mm_nasal_1mm": m1.measure(net, 1.0, bounds),
                "fovea": m24.measure(net),
                "depth_1mm_temporal": m3.patch_depths(net, p, (-1.0, 0.0), 0.3, bounds),
                "wiring_and_flow": m57.measure(net),
            }
            result[design][str(seed)] = nl.rounded(row, 5)
            print(design, seed, name, round(time.time() - start, 1), "s", flush=True)
            path.write_text(json.dumps(result, indent=1) + "\n")
    summary: dict = {}
    for design, eyes in result.items():
        table: dict[str, list[float]] = {}
        for seed, row in eyes.items():
            for key, value in flat(row):
                table.setdefault(key, []).append(value)
        summary[design] = {key: {"mean": float(np.mean(v)), "sd": float(np.std(v, ddof=1)) if len(v) > 1 else None, "min": float(np.min(v)), "max": float(np.max(v)), "eyes": len(v)} for key, v in table.items()}
    (WORK / "many_summary.json").write_text(json.dumps(nl.rounded(summary, 5), indent=1) + "\n")


if __name__ == "__main__":
    main()

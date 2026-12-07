"""How often a scan that the randomiser draws has an A-scan whose flow the reflectance takes
to exactly nothing. Settings and arithmetic only: no scene, no eye, no picture. Presets
without a notice."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from vivarium_eye_vessels.octa import compose
from vivarium_eye_vessels.octa.presets import PRESETS
from vivarium_eye_vessels.octa.randomise import draw


def main() -> None:
    out: dict[str, object] = {"scans_a_case": 400, "side": 100, "cases": []}
    for name in ("plex_3mm", "plex_6mm", "angiovue_6mm_hd"):
        device = PRESETS[name]
        for population in ("healthy", "clinic"):
            with_zero, most, blinks, least = 0, 0, 0, 0.0
            for seed in range(5000, 5400):
                scan = draw(device, seed, amount=1.0, population=population)
                log_r, _ = compose.reflectance((100, 100), scan, seed)
                factor = compose.flow_factor(log_r, scan.signal, device.flow_coupling)
                zeros = int((factor == 0).sum())
                with_zero += zeros > 0
                most = max(most, zeros)
                blinks += scan.blinks > 0
                least = min(least, float(np.min(log_r)))
            out["cases"].append(
                {
                    "preset": name,
                    "population": population,
                    "scans_with_an_a_scan_of_flow_factor_0": int(with_zero),
                    "most_such_a_scans_in_a_scan_of_10000": int(most),
                    "scans_with_a_blink": int(blinks),
                    "least_log10_reflectance": round(least, 3),
                }
            )
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n")
    for case in out["cases"]:
        print(case)


if __name__ == "__main__":
    main()

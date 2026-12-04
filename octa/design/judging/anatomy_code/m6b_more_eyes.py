"""Measurement 6 on further eyes: the 4 x 4 mm macular fields of seeds 1, 2 and 3 (0.7 mm about
the fovea left out), with the code of m6_free_zone.py. Writes anatomy_work/m6b.json."""

from __future__ import annotations

import json
import sys

import m6_free_zone as m6
import netlib as nl
from paths import DESIGNS, WORK

KZ = "zone_width_um (profile first reaches half of the plateau)"


def main() -> None:
    path = WORK / "m6b.json"
    result = json.loads(path.read_text()) if path.exists() else {}
    seeds = [int(a) for a in sys.argv[1:] if a.isdigit()] or [1, 2, 3]
    for design in [a for a in sys.argv[1:] if a in DESIGNS] or DESIGNS:
        result.setdefault(design, {})
        for seed in seeds:
            name = f"macula4_{seed}"
            if name in result[design]:
                continue
            net = nl.load(design, name)
            result[design][name] = m6.measure(net, ((0.0, 0.0), 0.7))
            r = result[design][name]
            print(design, name, {k.replace("arteries_", "A"): (row.get(KZ), round(r["summary"].get(k, {}).get("wall_to_nearest_superficial_capillary_um_median", float("nan")), 1)) for k, row in r["profiles"].items() if k.startswith("arteries")}, flush=True)
            path.write_text(json.dumps(nl.rounded(result), indent=1) + "\n")


if __name__ == "__main__":
    main()

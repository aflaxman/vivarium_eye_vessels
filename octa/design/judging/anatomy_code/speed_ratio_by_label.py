"""Speed in the deep bed over that in the superficial and intermediate beds, once more with the
capillaries taken by label (kind 3) instead of by calibre, per piece and weighted by length, on
the eight eyes. The reading by calibre (m57) counts every vessel of the design under 10 um, so
venules and arterioles of 8 to 10 um are in it. Writes anatomy_work/speed_ratio.json."""

from __future__ import annotations

import json

import numpy as np

import netlib as nl
import wiring as wr
from paths import DESIGNS, EIGHT_EYES, WORK


def main() -> None:
    result: dict = {}
    for design in DESIGNS:
        rows = {}
        for seed, name in EIGHT_EYES.items():
            net = nl.load(design, name)
            w = wr.read(net)
            cx, cy = net.centre
            half = net.side / 2
            mx, my = (net.x[net.a] + net.x[net.b]) / 2, (net.y[net.a] + net.y[net.b]) / 2
            ok = (np.abs(mx - cx) <= half) & (np.abs(my - cy) <= half) & np.isfinite(net.speed) & ~net.tree & ~w.connector
            length = net.length3
            row = {}
            for label, pick in (("by_label_kind_3", ok & (net.kind == 3)), ("by_calibre_under_10um", ok & (net.diameter_um < 10)), ("by_calibre_under_8um", ok & (net.diameter_um < 8))):
                upper, lower = pick & (w.bed_eff <= 2), pick & (w.bed_eff == 3)
                if upper.any() and lower.any():
                    row[label] = float(np.average(net.speed[lower], weights=length[lower]) / np.average(net.speed[upper], weights=length[upper]))
            rows[str(seed)] = row
            del net
        result[design] = {"eyes": rows}
        for label in ("by_label_kind_3", "by_calibre_under_10um", "by_calibre_under_8um"):
            v = np.array([r[label] for r in rows.values() if label in r])
            result[design][label] = {"mean": float(v.mean()), "sd": float(v.std(ddof=1))}
        print(design, {k: v for k, v in result[design].items() if k != "eyes"}, flush=True)
    (WORK / "speed_ratio.json").write_text(json.dumps(nl.rounded(result), indent=1) + "\n")


if __name__ == "__main__":
    main()

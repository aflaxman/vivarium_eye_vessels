"""Arithmetic for the erratum of addendum 1, B.3, row "m, random" (addendum 2, draft).

    python erratum_m_random.py        # writes erratum_m_random.json beside itself

The tail weight by calibre of addendum 1, w(d) = min(1, 0.61 m (1 - exp(-d / c)) /
(1 - exp(-35 / c))), at m = 0.3 for calibres of 17.7 and 28.9 um over the range of c
(7.5 to 100 um). No eye, no scan, no random draw and so no seed.
"""

from __future__ import annotations

import json
import math
from pathlib import Path


def weight(calibre_um: float, m: float, c_um: float) -> float:
    form = 0.61 * m * (1.0 - math.exp(-calibre_um / c_um)) / (1.0 - math.exp(-35.0 / c_um))
    return min(1.0, form)


def main() -> None:
    scales = [7.5, 12.5, 37.5, 100.0]
    found = {
        "what": "w(d) at m = 0.3, addendum 1's form; arithmetic, no eye and no seed",
        "by_c_um": {
            str(c): {str(d): round(weight(d, 0.3, c), 4) for d in (17.7, 28.9)}
            for c in scales
        },
    }
    grid = [7.5 * (100.0 / 7.5) ** (i / 2000.0) for i in range(2001)]
    for d in (17.7, 28.9):
        values = [weight(d, 0.3, c) for c in grid]
        found[f"range_at_{d}_um_over_c_7.5_to_100"] = [
            round(min(values), 4),
            round(max(values), 4),
        ]
        upper = [weight(d, 0.3, c) for c in grid if c >= 37.5]
        found[f"range_at_{d}_um_over_c_37.5_to_100"] = [
            round(min(upper), 4),
            round(max(upper), 4),
        ]
    found["lower_ends_of_the_box_value_on_the_band_addendum_1_B3"] = {
        "17.7": 0.15,
        "28.9": 0.22,
    }
    found["lowest_under_those_ends"] = {
        "17.7": round(0.15 - found["range_at_17.7_um_over_c_7.5_to_100"][0], 4),
        "28.9": round(0.22 - found["range_at_28.9_um_over_c_7.5_to_100"][0], 4),
    }
    Path(__file__).with_suffix(".json").write_text(json.dumps(found, indent=1) + "\n")
    print(json.dumps(found, indent=1))


if __name__ == "__main__":
    main()

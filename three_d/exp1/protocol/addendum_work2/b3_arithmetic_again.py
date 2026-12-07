"""The arithmetic of addendum 1, B.3 to B.5, computed again for the draft of addendum 2.

    python b3_arithmetic_again.py        # writes b3_arithmetic_again.json beside itself

Each entry gives the number as computed here and the number that addendum 1 prints.
Closed forms only: no eye, no scan, no random draw and so no seed.
"""

from __future__ import annotations

import json
import math
from pathlib import Path


def weight(d: float, m: float, c: float) -> float:
    return min(1.0, 0.61 * m * (1.0 - math.exp(-d / c)) / (1.0 - math.exp(-35.0 / c)))


def cap_from(m: float, c: float) -> float:
    need = (1.0 - math.exp(-35.0 / c)) / (0.61 * m)
    return -c * math.log(1.0 - need)


def log_share(low: float, high: float, a: float, b: float) -> float:
    return math.log(b / a) / math.log(high / low)


def main() -> None:
    rows = [
        (
            "cap reached at m = 1.8 from, um; c = 7.5, 12.5, 37.5, 100",
            [round(cap_from(1.8, c), 1) for c in (7.5, 12.5, 37.5, 100.0)],
            "17, 24, 30, 31",
        ),
        (
            "weight under 17.7 um over that under 47 um; c = 7.5, 37.5, 100; limit",
            [
                round((1 - math.exp(-17.7 / c)) / (1 - math.exp(-47.0 / c)), 3)
                for c in (7.5, 37.5, 100.0)
            ]
            + [round(17.7 / 47.0, 3)],
            "0.91, 0.53, 0.43; 0.38",
        ),
        (
            "weight under a capillary of 6.5 um, random family, least and most",
            [round(weight(6.5, 0.3, 100.0), 3), round(weight(6.5, 1.8, 7.5), 3)],
            "0.04 to 0.64",
        ),
        (
            "the same over the weight under 35 um, least and most",
            [
                round(weight(6.5, 0.3, 100.0) / weight(35.0, 0.3, 100.0), 3),
                round(weight(6.5, 1.8, 7.5) / weight(35.0, 1.8, 7.5), 3),
            ],
            "0.21 to 0.64",
        ),
        (
            "fixed family (m = 1.6, c = 12.5) at 6.5, 10, 15, 25 um",
            [round(weight(d, 1.6, 12.5), 3) for d in (6.5, 10.0, 15.0, 25.0)],
            "0.42; 0.57, 0.73, 0.90",
        ),
        (
            "random family at 10, 15, 25 um: least",
            [round(weight(d, 0.3, 100.0), 3) for d in (10.0, 15.0, 25.0)],
            "0.06, 0.09, 0.14",
        ),
        (
            "random family at 10, 15, 25 um: most",
            [round(weight(d, 1.8, 7.5), 3) for d in (10.0, 15.0, 25.0)],
            "0.82, 0.96, 1.00",
        ),
        (
            "grain between neighbours at G = 18, 12.8, 40 um",
            [round(math.exp(-((12.5 / g) ** 2)), 3) for g in (18.0, 12.8, 40.0)],
            "0.62, 0.385, 0.907",
        ),
        (
            "fade of 100 um at 150 um; 3,000 um over 187.5 um; 930 um, change a sample",
            [
                round(math.exp(-1.5), 3),
                round(math.exp(-187.5 / 3000.0), 3),
                round(1 - math.exp(-12.5 / 930.0), 4),
            ],
            "0.22; 0.94; 1.3 %",
        ),
        (
            "share of fading draws under 240 um: 15 to 3,000 and 15 to 400",
            [round(log_share(15, 3000, 15, 240), 3), round(log_share(15, 400, 15, 240), 3)],
            "52 %, 84 %",
        ),
        (
            "of all scans: fade under 240 um; under 50 um; 240 um or more or none",
            [
                round(0.8 * log_share(15, 3000, 15, 240), 3),
                round(0.8 * log_share(15, 3000, 15, 50), 3),
                round(1 - 0.8 * log_share(15, 3000, 15, 240), 3),
            ],
            "42 %, 18 %, 58 %",
        ),
        (
            "W uniform 9 to 40: in 27.5 to 35.9; in 11.8 to 18.6; above 27; above 35.9",
            [
                round((35.9 - 27.5) / 31, 3),
                round((18.6 - 11.8) / 31, 3),
                round(13 / 31, 3),
                round(4.1 / 31, 3),
            ],
            "27 %, 22 %, 42 %, 13 %",
        ),
        (
            "c above 37.5 um; r of 0.85 and more; r up to 0.6",
            [
                round(log_share(7.5, 100, 37.5, 100), 3),
                round(0.8 * 0.05 / 0.9, 3),
                round(0.2 + 0.8 * 0.6 / 0.9, 3),
            ],
            "38 %, 4.4 %, 73 %",
        ),
        (
            "axial shape at 40 um two samples away; sum form at W = 27 and 40 um",
            [
                round(math.exp(-4 * math.log(2) * 625 / 1600), 3),
                round(5 / (1.0645 * 27), 3),
                round(5 / (1.0645 * 40), 3),
            ],
            "0.34; 0.17, 0.12",
        ),
        (
            "1/e length at r = 0.6, p = 1.25, um",
            [round(12.5 / (-math.log(0.6)) ** (1 / 1.25), 1)],
            "21.4",
        ),
        (
            "largest of 1.38 values of a law even about 0 is at or below 0 with chance",
            [round(0.5**1.38, 3)],
            "(addendum 2, 6.4)",
        ),
    ]
    found = [
        {"what": what, "here": here, "addendum_1_prints": printed}
        for what, here, printed in rows
    ]
    Path(__file__).with_suffix(".json").write_text(json.dumps(found, indent=1) + "\n")
    for row in found:
        print(row["what"], "|", row["here"], "|", row["addendum_1_prints"])


if __name__ == "__main__":
    main()

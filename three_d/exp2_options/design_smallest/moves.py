"""How the differences that a row reads moved from 2,000 to 4,000 steps in 3D-1.

PILOT INFORMATION from an experiment that decided nothing. Reads the pilot reader's
`pilot/spread.json` (key `2_the_deciding_differences`: the d_i of every comparison at 2,000
and at 4,000 steps, which are those of `exp1/harness/runs/makings/making_1.json`) and
computes, for every comparison, the paired move g_i = d_i(4,000) - d_i(2,000), its mean,
its standard deviation and its standard error with three seeds and (same deviation
assumed) with five and seven. Nothing is trained, scored or evaluated. Writes `moves.json`.
Sizes are printed without their sign.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPREAD = HERE.parent / "pilot" / "spread.json"


def sd(values: list[float]) -> float:
    mean = sum(values) / len(values)
    return math.sqrt(sum((v - mean) ** 2 for v in values) / (len(values) - 1))


def main() -> None:
    rows = json.loads(SPREAD.read_text(encoding="utf-8"))["2_the_deciding_differences"]
    out: dict[str, dict[str, dict[str, float | int | None]]] = {}
    for row, entry in rows.items():
        out[row] = {}
        for name, c in entry["comparisons"].items():
            if "at_2000" not in c or "at_4000" not in c:
                continue
            low = c["at_2000"]["d_as_the_making_has_them"]
            high = c["at_4000"]["d_as_the_making_has_them"]
            if low is None or high is None or len(low) != len(high):
                continue
            g = [b - a for a, b in zip(low, high)]
            mean = sum(g) / len(g)
            deviation = sd(g)
            out[row][name] = {
                "margin": c.get("margin"),
                "bound": c.get("bound"),
                "n": len(g),
                "size_of_the_mean_move": abs(mean),
                "sd_of_the_moves": deviation,
                "se_3_seeds": deviation / math.sqrt(3),
                "se_5_seeds": deviation / math.sqrt(5),
                "se_7_seeds": deviation / math.sqrt(7),
                "sd_of_d_at_2000": c["at_2000"]["sd"],
                "sd_of_d_at_4000": c["at_4000"]["sd"],
                "size_of_the_mean_d_at_4000": abs(c["at_4000"]["mean"]),
                "size_of_the_mean_d_at_2000": abs(c["at_2000"]["mean"]),
            }
    (HERE / "moves.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    for row, comparisons in out.items():
        for name, v in comparisons.items():
            print(
                f"{row:5s} {name:28s} m={v['margin']} b={v['bound']} |move|={v['size_of_the_mean_move']:.4f} "
                f"sd(g)={v['sd_of_the_moves']:.4f} se3={v['se_3_seeds']:.4f} se5={v['se_5_seeds']:.4f} "
                f"sd_d={v['sd_of_d_at_2000']:.4f}/{v['sd_of_d_at_4000']:.4f} "
                f"|d|={v['size_of_the_mean_d_at_2000']:.3f}/{v['size_of_the_mean_d_at_4000']:.3f}"
            )


if __name__ == "__main__":
    main()

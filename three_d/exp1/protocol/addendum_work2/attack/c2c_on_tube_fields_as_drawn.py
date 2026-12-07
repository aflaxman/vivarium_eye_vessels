"""Check C2 (c) of addendum 1 (B.6) on scans of the tube fields as the cache will hold them:
the random family as drawn (scans 0 to 2) and the fixed family's own numbers (scan 0), by
the lines of ``corner_c1_c2c.py`` and by the maker's check. Tube fields of
``harness/cache_few/tubes`` (7001, 7006); no eye, no truth, no method.

    c2c_on_tube_fields_as_drawn.py OUT_JSON
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import corner_c1_c2c as probe
from corner_c1_c2c import volumes


def main(out: str) -> None:
    rows = []
    for field in (7001, 7006):
        eye = volumes.open_eye(probe.prefix_of(field), field)
        for family, q in (("random", 0), ("random", 1), ("random", 2), ("fixed", 0)):
            made = volumes.scan(eye, family, q)
            row = probe.row_of(made, f"{family} as the table has it, scan {q}")
            rows.append(row)
            print(
                json.dumps(
                    {
                        k: row[k]
                        for k in (
                            "field",
                            "q",
                            "family",
                            "instrument_seed",
                            "numbers",
                            "C2c_here",
                            "C2c_by_the_maker",
                            "C2_passes_a_b_c_by_the_maker",
                            "C1_here",
                        )
                    }
                ),
                flush=True,
            )
            Path(out).write_text(json.dumps(rows, indent=1) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])

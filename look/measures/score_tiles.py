"""What the readers of a tile test said, against the key.

    python score_tiles.py JOURNAL.jsonl KEY.json [OUT.json]

For every kind of tile: how many were judged, how many were taken for real, the mean of the
readers' leaning towards real (sure for real, 100 - sure for simulated), and, for the simulated
ones, how far that leaning parts them from the real tiles of the same reader (the share of pairs of
a real and a simulated tile in which the real one leans more to real; 0.5: cannot be told apart).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np


def main() -> None:
    names, results = {}, {}
    for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
        entry = json.loads(line)
        if entry["type"] == "started":
            names[entry["agentId"]] = int(entry["label"].split(":")[0].split()[-1])
        elif entry["type"] == "result" and entry.get("result"):
            results[names[entry["agentId"]]] = entry["result"]
    key = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    rows = []
    for reader, result in sorted(results.items()):
        said = {s["tile"]: s for s in result["squares"]}
        for k in (k for k in key if k["reader"] == reader):
            s = said.get(k["tile"])
            if s is None:
                print("reader", reader, "gave no word on tile", k["tile"])
                continue
            lean = s["sure"] if s["call"] == "real" else 100 - s["sure"]
            rows.append({**k, "call": s["call"], "sure": s["sure"], "lean": lean, "why": s["what_tells"]})
    kinds = sorted({(r["is"], r["variant"]) for r in rows})
    print("readers", sorted(results))
    print(f"{'kind':32}{'tiles':>7}{'taken for real':>16}{'lean to real':>14}{'told apart':>12}")

    def told(some: list[dict]) -> float:
        won, pairs = 0.0, 0
        for r in some:
            for q in rows:
                if q["is"] == "real" and q["reader"] == r["reader"]:
                    won += 1.0 if q["lean"] > r["lean"] else 0.5 if q["lean"] == r["lean"] else 0.0
                    pairs += 1
        return won / max(pairs, 1)

    for what, variant in [("real", None), *kinds]:
        some = [r for r in rows if r["is"] == what and (variant is None or r["variant"] == variant)]
        real = sum(r["call"] == "real" for r in some)
        lean = float(np.mean([r["lean"] for r in some]))
        apart = "" if what == "real" else f"{told(some):.2f}"
        label = "all real" if variant is None else f"{what}: {variant}"
        print(f"{label:32}{len(some):>7}{f'{real} ({100 * real / len(some):.0f} %)':>16}{lean:>14.0f}{apart:>12}")
    for reader in sorted(results):
        mine = [r for r in rows if r["reader"] == reader]
        right = sum((r["call"] == r["is"]) for r in mine)
        print(f"reader {reader}: {right} of {len(mine)} right")
    if len(sys.argv) > 3:
        Path(sys.argv[3]).write_text(json.dumps({"rows": rows, "results": results}, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()

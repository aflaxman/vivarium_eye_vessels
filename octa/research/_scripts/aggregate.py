"""Mean and spread between eyes of everything the measure_*.py scripts wrote.

Usage: aggregate.py NAME SEED [SEED ...]; writes cache/aggregate_<NAME>.json
Every leaf of the per-eye records that is a number becomes
{"mean", "sd", "min", "max", "n"} over the eyes.
"""

from __future__ import annotations

import json
import sys
from typing import Any

import numpy as np

import common as c


def gather(records: list[Any]) -> Any:
    first = records[0]
    if isinstance(first, dict):
        keys = [k for k in first if all(isinstance(r, dict) and k in r for r in records)]
        return {k: gather([r[k] for r in records]) for k in keys}
    if isinstance(first, bool):
        return {"share_true": float(np.mean([bool(r) for r in records])), "n": len(records)}
    if isinstance(first, (int, float)) and not isinstance(first, bool):
        return c.spread([float(r) for r in records])
    return first  # lists and text: the first eye's


def main() -> None:
    name = sys.argv[1]
    seeds = [int(s) for s in sys.argv[2:]]
    out: dict = {"seeds": seeds}
    for kind in ("fields", "state_measure", "faz", "crossings", "all_channels"):
        records = []
        for seed in seeds:
            path = c.CACHE / f"{kind}_{seed}.json"
            if path.exists():
                with open(path) as f:
                    records.append(json.load(f))
        if len(records) == len(seeds):
            out[kind] = gather(records)
            if kind == "faz":
                # directions are a list: gather them by direction
                by_direction = {}
                for k, direction in enumerate(records[0]["directions"]):
                    by_direction[direction["direction"]] = gather(
                        [r["directions"][k] for r in records]
                    )
                out["faz"]["by_direction"] = by_direction
    costs = []
    for path in sorted(c.CACHE.glob("cost_*.jsonl")):
        with open(path) as f:
            costs += [json.loads(line) for line in f if line.startswith("{")]
    growth = [r for r in costs if r["stage"] == "growth" and r["seed"] in seeds and not r["trace"]]
    geometry = [r for r in costs if r["stage"] == "geometry" and r["seed"] in seeds and not r["trace"]]
    baseline = [r for r in costs if r["stage"] == "baseline"]
    if growth and geometry:
        out["cost"] = {
            "growth": gather(growth),
            "geometry": gather(geometry),
            "rss_after_import_mb": c.spread([r["rss_after_import_mb"] for r in baseline]),
        }
    with open(c.CACHE / f"aggregate_{name}.json", "w") as f:
        json.dump(out, f, indent=1)
    print("wrote", c.CACHE / f"aggregate_{name}.json", "from", len(seeds), "eyes")


if __name__ == "__main__":
    main()

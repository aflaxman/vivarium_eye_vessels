"""First look at every network of the three designs: columns, counts, the description."""

from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

import interchange as ix
from paths import NETWORKS


def brief(value: object, depth: int = 0) -> str:
    if isinstance(value, dict):
        if depth >= 2:
            return "{" + ", ".join(list(value)[:12]) + ("..." if len(value) > 12 else "") + "}"
        return "{" + ", ".join(f"{k}: {brief(v, depth + 1)}" for k, v in list(value.items())[:40]) + "}"
    if isinstance(value, list):
        if len(value) > 6:
            return f"[list of {len(value)}: {brief(value[0], depth + 1)} ...]"
        return "[" + ", ".join(brief(v, depth + 1) for v in value) + "]"
    text = str(value)
    return text if len(text) < 90 else text[:90] + "..."


def main() -> None:
    only = sys.argv[1:] or None
    for design, table in NETWORKS.items():
        for name, prefix in table.items():
            if only and name not in only and design not in only:
                continue
            nodes, segments, meta = ix.load(prefix)
            print("=" * 100)
            print(design, name, prefix)
            print(" nodes", nodes.shape, list(nodes.columns), "index", nodes.index.dtype, nodes.index.min(), nodes.index.max(), "unique", nodes.index.is_unique)
            print(" segments", segments.shape, {c: str(t) for c, t in segments.dtypes.items()})
            print(" x", nodes.x.min().round(3), nodes.x.max().round(3), "y", nodes.y.min().round(3), nodes.y.max().round(3), "depth mm", nodes.depth.min().round(4), nodes.depth.max().round(4))
            counts = segments.groupby(["bed", "kind"]).size().unstack(fill_value=0)
            print(counts.to_string())
            radius = segments.radius * 2000
            print(" lumen um by bed/kind (median, min, max):")
            print(segments.assign(d=radius).groupby(["bed", "kind"]).d.agg(["median", "min", "max"]).round(2).to_string())
            for column in ("flow", "speed"):
                finite = np.isfinite(segments[column])
                print(f" {column}: finite {finite.mean():.3f}", segments.assign(f=finite).groupby(["bed", "kind"]).f.mean().round(2).to_dict())
            print(" extra node columns:", [c for c in nodes.columns if c not in ("x", "y", "depth")])
            print(" extra segment columns:", [c for c in segments.columns if c not in ("a", "b", "radius", "kind", "bed", "flow", "speed")])
            for column in segments.columns:
                if column not in ("a", "b", "radius", "kind", "bed", "flow", "speed"):
                    values = segments[column]
                    if values.nunique() < 40:
                        print("   ", column, values.value_counts().sort_index().to_dict())
                    else:
                        print("   ", column, values.describe().round(4).to_dict())
            print(" meta keys:", list(meta))
            for key, value in meta.items():
                print("   ", key, "=", brief(value))


if __name__ == "__main__":
    pd.set_option("display.width", 250)
    main()

"""Two runs of the same call in two processes: are the files identical?

    python compare_runs.py DESIGN NAME_A NAME_B [LABEL]

Compares the bytes of the two parquet tables (and of the layer file if a design writes one), and
the description file once the entries that record time and memory have been taken out. Where
the bytes differ the tables are compared value by value. Writes <design>/logs/LABEL.same.json.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent.parent
VOLATILE = {"seconds", "peak_memory_mb", "timing_s", "cost", "seconds_geometry", "seconds_plan", "seconds_network"}


def digest(path: Path) -> str | None:
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None


def strip(value):
    if isinstance(value, dict):
        return {k: strip(v) for k, v in value.items() if k not in VOLATILE}
    if isinstance(value, list):
        return [strip(v) for v in value]
    return value


def differing(a, b, path: str = "") -> list[str]:
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append(f"{path}/{k} (only in one)")
            else:
                out += differing(a[k], b[k], f"{path}/{k}")
        return out
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{path} (lengths {len(a)} and {len(b)})"]
        out = []
        for i, (u, v) in enumerate(zip(a, b)):
            out += differing(u, v, f"{path}[{i}]")
            if len(out) > 20:
                break
        return out
    return [] if (a == b or (a != a and b != b)) else [f"{path}: {a!r} != {b!r}"]


def tables(path_a: Path, path_b: Path) -> dict:
    a, b = pd.read_parquet(path_a), pd.read_parquet(path_b)
    out: dict = dict(rows=[int(len(a)), int(len(b))], columns_equal=list(a.columns) == list(b.columns))
    if len(a) != len(b) or list(a.columns) != list(b.columns):
        return out
    worst = {}
    for column in a.columns:
        u, v = a[column].to_numpy(), b[column].to_numpy()
        if u.dtype.kind == "f":
            same = (u == v) | (np.isnan(u) & np.isnan(v))
            if not same.all():
                worst[column] = dict(rows_that_differ=int((~same).sum()), largest_difference=float(np.nanmax(np.abs(u - v))))
        elif not np.array_equal(u, v):
            worst[column] = dict(rows_that_differ=int((u != v).sum()))
    out["columns_that_differ"] = worst
    out["values_identical"] = not worst
    return out


def compare(design: str, name_a: str, name_b: str) -> dict:
    base = HERE / design / "networks"
    out: dict = dict(design=design, a=name_a, b=name_b, files={})
    for suffix in ("_nodes.parquet", "_segments.parquet", "_layers.npz"):
        da, db = digest(base / f"{name_a}{suffix}"), digest(base / f"{name_b}{suffix}")
        if da is None and db is None:
            continue
        entry = dict(bytes_identical=da == db, sha256_a=da, sha256_b=db)
        if da != db and suffix.endswith(".parquet"):
            entry["tables"] = tables(base / f"{name_a}{suffix}", base / f"{name_b}{suffix}")
        if da != db and suffix.endswith(".npz"):
            za, zb = np.load(base / f"{name_a}{suffix}"), np.load(base / f"{name_b}{suffix}")
            entry["arrays_identical"] = bool(sorted(za.files) == sorted(zb.files) and all(np.array_equal(za[k], zb[k]) for k in za.files))
        out["files"][suffix] = entry
    ja = strip(json.loads((base / f"{name_a}.json").read_text()))
    jb = strip(json.loads((base / f"{name_b}.json").read_text()))
    diff = differing(ja, jb)
    out["description_identical_without_time_and_memory"] = not diff
    out["description_differences"] = diff[:20]
    out["description_bytes_identical"] = digest(base / f"{name_a}.json") == digest(base / f"{name_b}.json")
    return out


if __name__ == "__main__":
    design, name_a, name_b = sys.argv[1:4]
    label = sys.argv[4] if len(sys.argv) > 4 else f"{name_a}__{name_b}"
    result = compare(design, name_a, name_b)
    (HERE / design / "logs" / f"{label}.same.json").write_text(json.dumps(result, indent=1, default=float) + "\n")
    print(json.dumps(result, indent=1, default=float))

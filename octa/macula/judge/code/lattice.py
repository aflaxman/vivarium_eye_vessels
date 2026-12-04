"""Is a lattice left in where the drawn vessels end? (the design "branches" lays the ends of its branches on a
square lattice of 0.195 mm with a jitter of 0.3 pitches; arterial and venous ends alternate like a chessboard)

    harness/py.sh code/lattice.py NAME [NAME ...]        -> out/lattice.json

For the tips of drawn vessels in the 3 mm field (nodes at which exactly one drawn piece ends and nothing else that
is drawn): the structure factor S(k) = |sum exp(i k x)|^2 / N at the lattice's own wave vectors, over N. 1 would be
a perfect lattice, 1/N is what points without order give on average. For all tips: k = 2 pi / pitch along x and y;
for the tips of one kind: k = (pi / pitch) (1, +-1).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

J = Path(__file__).resolve().parents[1]
PITCH = 0.195


def tips(prefix: Path) -> dict:
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    seg = pd.read_parquet(f"{prefix}_segments.parquet")
    meta = json.loads(Path(f"{prefix}.json").read_text())
    xy = nodes[["x", "y"]].to_numpy(float)
    a, b, role, kind = seg["a"].to_numpy(int), seg["b"].to_numpy(int), seg["role"].to_numpy(int), seg["kind"].to_numpy(int)
    names = {"drawn vessel"} | set(meta.get("tree_roles") or [])
    drawn = np.isin(role, [k for k, n in enumerate(meta["roles"]) if n in names])
    deg = np.bincount(np.r_[a[drawn], b[drawn]], minlength=len(xy))
    kind_at = np.zeros(len(xy), int)
    kind_at[a[drawn]] = kind[drawn]
    kind_at[b[drawn]] = kind[drawn]
    (cx, cy), half = meta["field"]["centre"], meta["field"]["side"] / 2
    tip = (deg == 1) & (np.abs(xy[:, 0] - cx) < half) & (np.abs(xy[:, 1] - cy) < half)
    return {"all": xy[tip], "arterial": xy[tip & (kind_at == 1)], "venous": xy[tip & (kind_at == 2)]}


def factor(points: np.ndarray, k: tuple) -> float:
    if len(points) == 0:
        return float("nan")
    phase = points[:, 0] * k[0] + points[:, 1] * k[1]
    return float(np.abs(np.exp(1j * phase).sum()) ** 2 / len(points) ** 2)


def main() -> None:
    out = {}
    q = 2 * np.pi / PITCH
    rng = np.random.default_rng(1)
    for name in sys.argv[1:]:
        design, seed = name.split("_")
        t = tips(J / "networks" / f"{design}_eye{seed}")
        entry = {"tips in the field: all, arterial, venous": [len(t["all"]), len(t["arterial"]), len(t["venous"])]}
        entry["all tips at the lattice's wave vectors (x, y)"] = [round(factor(t["all"], (q, 0.0)), 4), round(factor(t["all"], (0.0, q)), 4)]
        for kind in ("arterial", "venous"):
            entry[f"{kind} tips at the wave vectors of one colour of the chessboard"] = [round(factor(t[kind], (q / 2, q / 2)), 4), round(factor(t[kind], (q / 2, -q / 2)), 4)]
        # what the same number of points gives at wave vectors of the same length in other directions (no lattice there)
        other = [factor(t["all"], (q * np.cos(th), q * np.sin(th))) for th in rng.uniform(0.2, 1.37, 200)]
        entry["all tips at the same wave length in 200 other directions: median, 95 %"] = [round(float(np.median(other)), 4), round(float(np.quantile(other, 0.95)), 4)]
        out[name] = entry
        print(name, json.dumps(entry), flush=True)
    path = J / "out" / "lattice.json"
    done = json.loads(path.read_text()) if path.exists() else {}
    done.update(out)
    path.write_text(json.dumps(done, indent=1) + "\n")


if __name__ == "__main__":
    main()

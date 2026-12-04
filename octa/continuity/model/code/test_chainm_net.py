"""A synthetic network in exchange format, for the tests of this folder."""
import json
from pathlib import Path

import numpy as np
import pandas as pd


def write_net(folder: Path, name: str, vessels: list) -> None:
    """vessels: (points [(x, y, depth_mm)], radius_mm, role). Pieces of 10 um; one flow value so that each
    vessel is fed at its first point and drained at its last."""
    xyz, rows = [], []
    for v, (points, radius, role) in enumerate(vessels):
        pts = [np.array(points[0], float)]
        for p, q in zip(points[:-1], points[1:]):
            p, q = np.array(p, float), np.array(q, float)
            k = max(1, int(np.ceil(np.linalg.norm(q - p) / 0.01)))
            pts += [p + (q - p) * (i + 1) / k for i in range(k)]
        first = len(xyz)
        xyz += pts
        rows += [(first + i, first + i + 1, radius, 3, 1, 1e-5, 1.0, role, -1, v) for i in range(len(pts) - 1)]
    nodes = pd.DataFrame(np.array(xyz), columns=["x", "y", "depth"])
    nodes["pressure"] = np.nan
    seg = pd.DataFrame(rows, columns=["a", "b", "radius", "kind", "bed", "flow", "speed", "role", "unit", "link"])
    # pressure 0 at the last node of every vessel (a drain), so that the system has its boundary
    last = seg.groupby("link")["b"].max().to_numpy()
    nodes.loc[last, "pressure"] = 0.0
    nodes.to_parquet(folder / f"{name}_nodes.parquet")
    seg.to_parquet(folder / f"{name}_segments.parquet")
    (folder / f"{name}.json").write_text(json.dumps({"field": {"centre": [0.0, 0.0], "side": 3.0, "margin": 0.4}, "roles": ["drawn vessel", "a", "b", "capillary"]}))
    g = np.linspace(-2.0, 2.0, 41)
    flat = lambda v: np.full((41, 41), v)  # noqa: E731
    np.savez(folder / f"{name}_layers.npz", x=g, y=g, z_nfl_gcl=flat(0.02), z_gcl_ipl=flat(0.06), z_ipl_inl=flat(0.10), z_inl_opl=flat(0.14), z_opl_onl=flat(0.17), z_rpe=flat(0.30))

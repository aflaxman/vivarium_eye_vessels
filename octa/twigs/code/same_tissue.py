"""Is a field the same tissue inside a larger field of the same eye, piece by piece?

    compare(small, large, side=3.0) -> dict

A piece of the small network whose middle lies in the field proper (side x side about the centre) is looked
up in the large network by its two ends, each rounded to 1 nm in x, y and depth. It "is there" if the large
network has a piece with those ends, and "the same" if that piece has the same lumen (to 1e-12 mm), kind, bed
and role. The other way round too: pieces of the large network with their middle in the field proper that the
small one does not have. Counted for the drawn pieces (by role name) and for the rest.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import twigs as T


def _keys(net: T.Network) -> pd.DataFrame:
    seg = net.segments
    n = net.nodes
    q = np.round(np.c_[n["x"].to_numpy(float), n["y"].to_numpy(float), n["depth"].to_numpy(float)] * 1e6).astype(np.int64)
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    ka, kb = q[a], q[b]
    swap = (ka[:, 0] > kb[:, 0]) | ((ka[:, 0] == kb[:, 0]) & ((ka[:, 1] > kb[:, 1]) | ((ka[:, 1] == kb[:, 1]) & (ka[:, 2] > kb[:, 2]))))
    lo, hi = np.where(swap[:, None], kb, ka), np.where(swap[:, None], ka, kb)
    out = pd.DataFrame(np.c_[lo, hi], columns=["x0", "y0", "z0", "x1", "y1", "z1"])
    x, y = n["x"].to_numpy(float), n["y"].to_numpy(float)
    out["mx"], out["my"] = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    roles = net.meta.get("roles", [])
    drawn = [k for k, name in enumerate(roles) if name in ("drawn vessel", T.PATHWAY_ROLE)]
    out["drawn"] = np.isin(seg["role"].to_numpy(), drawn)
    out["role_name"] = [roles[r] if r < len(roles) else str(r) for r in seg["role"].to_numpy()]
    for c in ("radius", "kind", "bed"):
        out[c] = seg[c].to_numpy()
    return out


def compare(small: T.Network, large: T.Network, side: float = 3.0, centre: tuple[float, float] = (0.0, 0.0)) -> dict:
    ks, kl = _keys(small), _keys(large)
    half = side / 2.0
    ends = ["x0", "y0", "z0", "x1", "y1", "z1"]
    out = {}
    for name, first, second in (("small_in_large", ks, kl), ("large_in_small", kl, ks)):
        inside = first[(np.abs(first["mx"] - centre[0]) <= half) & (np.abs(first["my"] - centre[1]) <= half)]
        merged = inside.merge(second.drop_duplicates(ends), on=ends, how="left", suffixes=("", "_o"), indicator=True)
        there = merged["_merge"] == "both"
        same = there & (np.abs(merged["radius"] - merged["radius_o"]) <= 1e-12) & (merged["kind"] == merged["kind_o"]) & (merged["bed"] == merged["bed_o"]) & (merged["role_name"] == merged["role_name_o"])
        entry = {}
        for label, pick in (("drawn", merged["drawn"]), ("other", ~merged["drawn"])):
            entry[label] = {"pieces": int(pick.sum()), "not_there": int((pick & ~there).sum()), "there_but_different": int((pick & there & ~same).sum())}
        out[name] = entry
    return out

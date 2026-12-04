"""How two networks of the prototype (tables in memory or files of a prefix) differ: by bytes of the columns, and piece by piece."""
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

GEOMETRY = ("a", "b", "radius", "kind", "bed", "role", "unit")


def load(prefix):
    return pd.read_parquet(f"{prefix}_nodes.parquet"), pd.read_parquet(f"{prefix}_segments.parquet")


def same_tables(n0, s0, n1, s1, columns=GEOMETRY + ("link",)):
    """Equal row for row in the places of the nodes and in the named columns of the pieces."""
    if len(n0) != len(n1) or len(s0) != len(s1):
        return False
    ok = all(np.array_equal(n0[c].to_numpy(), n1[c].to_numpy()) for c in ("x", "y", "depth"))
    return ok and all(np.array_equal(s0[c].to_numpy(), s1[c].to_numpy()) for c in columns)


def pieces(nodes, seg, box=None):
    """One row per piece: the places of its two ends (the lower first), radius and labels; optionally only the middles in a box."""
    xyz = nodes[["x", "y", "depth"]].to_numpy()
    a, b = xyz[seg["a"].to_numpy()], xyz[seg["b"].to_numpy()]
    swap = (a[:, 0] > b[:, 0]) | ((a[:, 0] == b[:, 0]) & (a[:, 1] > b[:, 1])) | ((a[:, 0] == b[:, 0]) & (a[:, 1] == b[:, 1]) & (a[:, 2] > b[:, 2]))
    lo, hi = np.where(swap[:, None], b, a), np.where(swap[:, None], a, b)
    rows = np.column_stack([lo, hi, seg["radius"].to_numpy(), seg[["kind", "bed", "role", "unit"]].to_numpy().astype(float)])
    if box is not None:
        mid = 0.5 * (a + b)
        keep = (mid[:, 0] >= box[0]) & (mid[:, 0] <= box[2]) & (mid[:, 1] >= box[1]) & (mid[:, 1] <= box[3])
        rows = rows[keep]
    return rows


def differ(rows0, rows1, tol=0.0):
    """Pieces of rows0 without a partner in rows1 (both ends at the same places: to the last bit with tol 0, else within
    tol), and the reverse, and the pieces matched in place that have another lumen or label.
    Returns (only in 0, only in 1, matched in place but with another lumen or label)."""
    if len(rows0) == 0 or len(rows1) == 0:
        return len(rows0), len(rows1), 0
    if tol == 0.0:
        key0 = np.ascontiguousarray(rows0[:, :6] + 0.0).view(np.dtype((np.void, 48))).ravel()
        key1 = np.ascontiguousarray(rows1[:, :6] + 0.0).view(np.dtype((np.void, 48))).ravel()
        order = np.argsort(key1)
        pos = np.clip(np.searchsorted(key1[order], key0), 0, len(key1) - 1)
        j = order[pos]
        found = key1[j] == key0
    else:
        d, j = cKDTree(rows1[:, :6]).query(rows0[:, :6], distance_upper_bound=tol)
        found = np.isfinite(d)
        j = np.minimum(j, len(rows1) - 1)
    other = found & ~np.all(rows0[:, 6:] == rows1[j, 6:], axis=1)
    back = np.zeros(len(rows1), bool)
    back[j[found]] = True
    return int((~found).sum()), int((~back).sum()), int(other.sum())

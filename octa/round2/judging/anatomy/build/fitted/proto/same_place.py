"""Is the bed of a place the same in two fields that hold it?

    python same_place.py SMALL_PREFIX LARGE_PREFIX

For every piece of the small network whose middle lies in its field proper (without the margin):
is there a piece in the large network with both ends at the same place (x, y and depth within 1 nm,
either way round), and has it the same lumen, kind, bed and role? And the other way round for the
pieces of the large network in that square.
"""
from __future__ import annotations

import json
import sys

import numpy as np

import interchange as ix


def pieces(prefix):
    nodes, seg, meta = ix.load(prefix)
    x, y, z = nodes["x"].to_numpy(), nodes["y"].to_numpy(), nodes["depth"].to_numpy()
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    q = lambda v: np.round(v * 1e6).astype(np.int64)  # noqa: E731  nanometres
    pa = np.column_stack([q(x[a]), q(y[a]), q(z[a])])
    pb = np.column_stack([q(x[b]), q(y[b]), q(z[b])])
    swap = (pa[:, 0] > pb[:, 0]) | ((pa[:, 0] == pb[:, 0]) & (pa[:, 1] > pb[:, 1]))
    lo, hi = np.where(swap[:, None], pb, pa), np.where(swap[:, None], pa, pb)
    key = np.column_stack([lo, hi])
    mid = np.column_stack([0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])])
    length = np.hypot(x[a] - x[b], y[a] - y[b])
    return key, mid, length, seg, meta


def compare(small, large):
    ks, ms, ls, ss, metas = pieces(small)
    kl, ml, ll, sl, metal = pieces(large)
    c, half = metas["field"]["centre"], metas["field"]["side"] / 2
    ins = (np.abs(ms[:, 0] - c[0]) < half) & (np.abs(ms[:, 1] - c[1]) < half)
    inl = (np.abs(ml[:, 0] - c[0]) < half) & (np.abs(ml[:, 1] - c[1]) < half)
    void = np.dtype((np.void, ks.dtype.itemsize * 6))
    vs = np.ascontiguousarray(ks).view(void).ravel()
    vl = np.ascontiguousarray(kl).view(void).ravel()
    order = np.argsort(vl)
    pos = np.clip(np.searchsorted(vl[order], vs), 0, len(vl) - 1)
    found = vl[order][pos] == vs
    match = order[pos]
    same = {}
    for col in ("radius", "kind", "bed", "role"):
        same[col] = np.isclose(ss[col].to_numpy(), sl[col].to_numpy()[match], rtol=1e-9, atol=1e-12) & found
    back = np.isin(vl, vs)
    inner = (np.abs(ms[:, 0] - c[0]) < half - 0.5) & (np.abs(ms[:, 1] - c[1]) < half - 0.5)
    out = dict(
        pieces_in_small_field=int(ins.sum()),
        with_the_same_piece_in_the_large=int((ins & found).sum()),
        share=float((ins & found).sum() / max(ins.sum(), 1)),
        share_of_length=float(ls[ins & found].sum() / max(ls[ins].sum(), 1e-12)),
        share_half_a_mm_inside=float((inner & found).sum() / max(inner.sum(), 1)),
        pieces_of_large_in_that_square=int(inl.sum()),
        of_those_in_the_small=float((inl & back).sum() / max(inl.sum(), 1)),
        same_lumen_of_those_found=float(same["radius"][ins & found].mean()) if (ins & found).any() else None,
        same_kind_bed_role_of_those_found=float((same["kind"] & same["bed"] & same["role"])[ins & found].mean()) if (ins & found).any() else None,
        by_bed={int(k): float((ins & found & (ss["bed"].to_numpy() == k)).sum() / max((ins & (ss["bed"].to_numpy() == k)).sum(), 1)) for k in range(5)},
        by_bed_missing={int(k): int((ins & ~found & (ss["bed"].to_numpy() == k)).sum()) for k in range(5)},
    )
    miss = ms[ins & ~found]
    if len(miss):
        edge = half - np.maximum(np.abs(miss[:, 0] - c[0]), np.abs(miss[:, 1] - c[1]))
        out["missing_distance_from_field_edge_mm"] = dict(median=float(np.median(edge)), most=float(edge.max()))
    return out


if __name__ == "__main__":
    print(json.dumps(compare(sys.argv[1], sys.argv[2]), indent=1))

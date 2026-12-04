"""Do two fields of one eye hold the same vessels where they overlap?

    python same_tissue.py PREFIX_A PREFIX_B

Compares, inside the field proper of both (margins left out), every segment by the places
of its two ends (to a nanometre in the plane and in depth), then its lumen and its flow.
"""

from __future__ import annotations

import sys

import numpy as np

import interchange as ix


def keyed(prefix: str, box: tuple[float, float, float, float]) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    """The segments of a network whose middle lies in the box, in an order that depends on
    nothing but their places, bed and lumen."""
    nodes, seg, _ = ix.load(prefix)
    x, y, d = nodes["x"].to_numpy(), nodes["y"].to_numpy(), nodes["depth"].to_numpy()
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    index = np.flatnonzero((mx > box[0]) & (mx < box[1]) & (my > box[2]) & (my < box[3]))
    q = lambda v: np.round(v * 1e6).astype(np.int64)
    ends_a = np.column_stack([q(x[a[index]]), q(y[a[index]]), q(d[a[index]])])
    ends_b = np.column_stack([q(x[b[index]]), q(y[b[index]]), q(d[b[index]])])
    swap = np.zeros(len(index), bool)
    for column in (2, 1, 0):  # the end that comes first by x, then y, then depth
        differ = ends_a[:, column] != ends_b[:, column]
        swap = np.where(differ, ends_a[:, column] > ends_b[:, column], swap)
    first = np.where(swap[:, None], ends_b, ends_a)
    second = np.where(swap[:, None], ends_a, ends_b)
    radius = seg["radius"].to_numpy()[index]
    key = np.column_stack([first, second, seg["bed"].to_numpy()[index], q(radius * 1e3)])
    order = np.lexsort(key.T[::-1])
    return key[order], dict(radius=radius[order], flow=np.abs(seg["flow"].to_numpy()[index][order]),
                            length=np.hypot(x[a[index]] - x[b[index]], y[a[index]] - y[b[index]])[order])


def overlap(meta_a: dict, meta_b: dict, inset: float = 0.0) -> tuple[float, float, float, float]:
    boxes = []
    for meta in (meta_a, meta_b):
        (cx, cy), half = meta["field"]["centre"], meta["field"]["side"] / 2 - inset
        boxes.append((cx - half, cx + half, cy - half, cy + half))
    return (max(boxes[0][0], boxes[1][0]), min(boxes[0][1], boxes[1][1]), max(boxes[0][2], boxes[1][2]), min(boxes[0][3], boxes[1][3]))


def compare(prefix_a: str, prefix_b: str, inset: float = 0.0) -> dict:
    _, _, meta_a = ix.load(prefix_a)
    _, _, meta_b = ix.load(prefix_b)
    box = overlap(meta_a, meta_b, inset)
    ka, va = keyed(prefix_a, box)
    kb, vb = keyed(prefix_b, box)
    places = lambda k: [tuple(row) for row in k[:, :7]]  # ends and bed, the lumen left out
    in_a, in_b = {}, {}
    for store, keys in ((in_a, places(ka)), (in_b, places(kb))):
        for i, k in enumerate(keys):
            store.setdefault(k, []).append(i)
    pairs = [(i, j) for k, rows in in_a.items() if k in in_b and len(rows) == len(in_b[k]) for i, j in zip(rows, in_b[k])]
    ia, ib = (np.array([p[0] for p in pairs], dtype=int), np.array([p[1] for p in pairs], dtype=int)) if pairs else (np.zeros(0, int), np.zeros(0, int))
    only_a = np.setdiff1d(np.arange(len(ka)), ia)
    only_b = np.setdiff1d(np.arange(len(kb)), ib)
    relative = np.abs(va["flow"][ia] - vb["flow"][ib]) / np.maximum(np.maximum(va["flow"][ia], vb["flow"][ib]), 1e-12)
    relative = relative[np.isfinite(relative)]
    return dict(
        overlap_box=box,
        segments_a=int(len(ka)), segments_b=int(len(kb)), in_both=int(len(ia)),
        only_a=int(len(only_a)), only_b=int(len(only_b)),
        length_share_only_a=float(va["length"][only_a].sum() / max(va["length"].sum(), 1e-12)),
        length_share_only_b=float(vb["length"][only_b].sum() / max(vb["length"].sum(), 1e-12)),
        segments_with_another_lumen=int((np.abs(va["radius"][ia] - vb["radius"][ib]) > 1e-9).sum()),
        flow_relative_difference_median=float(np.median(relative)) if len(relative) else None,
        flow_relative_difference_p95=float(np.percentile(relative, 95)) if len(relative) else None,
    )


if __name__ == "__main__":
    import json
    print(json.dumps(compare(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 0.0), indent=1))

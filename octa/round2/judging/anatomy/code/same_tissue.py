"""Is a place of the eye the same in two networks that hold it? Piece by piece.

    python same_tissue.py PREFIX_A PREFIX_B OUT.json [--region field|saved]

A piece is a row of the segment table: two ends (x, y, depth), a lumen, kind, bed and role. Two
pieces are the same when both ends agree to TOLERANCE (1 nm; the ends in either order). The region
that both networks must agree on is, by default, what the smaller of the two saves (its field and
margin: "the files hold field and margin, complete and the same in every field"); with
`--region field` only its field proper. A piece counts for the region when its middle lies in it.

Reported both ways (A in B, B in A): pieces in the region, pieces without the same piece in the
other network, pieces with another lumen (more than 1e-9 mm), another kind, bed or role; by bed and
for the drawn vessels; and for the pieces without a partner how far their middle lies inside the
edge of the region (a difference at the very edge is a matter of which pieces are written, one
deep inside is a fault of the rules). The judge's own code; no designer's comparison is used.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

TOLERANCE = 1e-6  # mm
BEDS = {0: "nerve fibre layer", 1: "superficial", 2: "intermediate", 3: "deep", 4: "connecting"}


def pieces(prefix: str) -> tuple[pd.DataFrame, dict]:
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    seg = pd.read_parquet(f"{prefix}_segments.parquet")
    meta = json.loads(Path(f"{prefix}.json").read_text())
    index = pd.Index(nodes.index)
    a, b = index.get_indexer(seg["a"].to_numpy()), index.get_indexer(seg["b"].to_numpy())
    xyz = nodes[["x", "y", "depth"]].to_numpy(float)
    pa, pb = xyz[a], xyz[b]
    # the ends in a fixed order: by x, by y where x agrees to 1e-9, by depth where y agrees too
    d = pa - pb
    swap = np.where(np.abs(d[:, 0]) > 1e-9, d[:, 0] > 0, np.where(np.abs(d[:, 1]) > 1e-9, d[:, 1] > 0, d[:, 2] > 0))
    first = np.where(swap[:, None], pb, pa)
    second = np.where(swap[:, None], pa, pb)
    out = pd.DataFrame(np.hstack([first, second]), columns=["x0", "y0", "z0", "x1", "y1", "z1"])
    out["radius"] = seg["radius"].to_numpy(float)
    for column in ("kind", "bed", "role"):
        out[column] = seg[column].to_numpy(int) if column in seg else -1
    out["mx"] = (out["x0"] + out["x1"]) / 2
    out["my"] = (out["y0"] + out["y1"]) / 2
    return out, meta


def one_way(a: pd.DataFrame, b: pd.DataFrame, box: tuple[float, float, float, float]) -> dict:
    x0, y0, x1, y1 = box
    inside = ((a["mx"] >= x0) & (a["mx"] <= x1) & (a["my"] >= y0) & (a["my"] <= y1)).to_numpy()
    s = a[inside].reset_index(drop=True)
    keys = ["x0", "y0", "z0", "x1", "y1", "z1"]
    if len(s) == 0 or len(b) == 0:
        return {"pieces": int(len(s))}
    dist, index = cKDTree(b[keys].to_numpy()).query(s[keys].to_numpy(), distance_upper_bound=1e-3)
    found = dist <= TOLERANCE
    near = np.isfinite(dist)
    partner = b.iloc[np.minimum(index, len(b) - 1)].reset_index(drop=True)
    other_lumen = found & (np.abs(partner["radius"].to_numpy() - s["radius"].to_numpy()) > 1e-9)
    other_label = found & ((partner["kind"].to_numpy() != s["kind"].to_numpy()) | (partner["bed"].to_numpy() != s["bed"].to_numpy()) | (partner["role"].to_numpy() != s["role"].to_numpy()))
    to_edge = np.minimum.reduce([s["mx"].to_numpy() - x0, x1 - s["mx"].to_numpy(), s["my"].to_numpy() - y0, y1 - s["my"].to_numpy()])
    lost = ~found
    drawn = (s["role"] == 0).to_numpy()
    out: dict = {
        "pieces": int(len(s)),
        "without_the_same_piece": int(lost.sum()),
        "of_these_within_1um_of_a_piece_of_the_other": int((lost & near).sum()),
        "with_another_lumen": int(other_lumen.sum()),
        "largest_difference_of_lumen_um": float(2000 * np.abs(partner["radius"].to_numpy() - s["radius"].to_numpy())[found].max()) if found.any() else None,
        "with_another_kind_bed_or_role": int(other_label.sum()),
        "largest_distance_of_matched_ends_mm": float(dist[found].max()) if found.any() else None,
        "by_bed (pieces that are not drawn)": {
            BEDS.get(int(k), str(k)): {
                "pieces": int(((s["bed"] == k).to_numpy() & ~drawn).sum()),
                "without": int((lost & (s["bed"] == k).to_numpy() & ~drawn).sum()),
                "another_lumen": int((other_lumen & (s["bed"] == k).to_numpy() & ~drawn).sum()),
                "farthest_inside_the_edge_um (a piece without a partner or with another lumen)": float(1e3 * to_edge[(lost | other_lumen) & (s["bed"] == k).to_numpy() & ~drawn].max()) if ((lost | other_lumen) & (s["bed"] == k).to_numpy() & ~drawn).any() else None,
            }
            for k in sorted(s["bed"].unique())
        },
        "drawn_vessels": {"pieces": int(drawn.sum()), "without": int((lost & drawn).sum()), "another_lumen": int((other_lumen & drawn).sum())},
    }
    if lost.any():
        q = np.quantile(1e3 * to_edge[lost], [0.0, 0.5, 0.9, 1.0])
        out["pieces_without_a_partner: um inside the edge of the region (least, median, 90 %, most)"] = [float(v) for v in q]
        for limit in (20, 100, 300):
            out[f"pieces_without_a_partner_more_than_{limit}um_inside"] = int((lost & (to_edge > limit / 1000)).sum())
        order = np.argsort(-to_edge[lost])[:6]
        ex = s[lost].iloc[order]
        out["examples (x, y, bed, role, um inside)"] = [[round(float(r.mx), 4), round(float(r.my), 4), int(r.bed), int(r.role), round(float(1e3 * e), 1)] for r, e in zip(ex.itertuples(), to_edge[lost][order])]
    if other_lumen.any():
        q = np.quantile(1e3 * to_edge[other_lumen], [0.0, 0.5, 1.0])
        out["pieces_with_another_lumen: um inside the edge (least, median, most)"] = [float(v) for v in q]
    # pieces written twice in one network (two vessels on top of each other)
    dup = s.duplicated(subset=keys).sum()
    out["pieces_written_twice_in_this_network"] = int(dup)
    return out


def compare(prefix_a: str, prefix_b: str, region: str = "saved") -> dict:
    a, meta_a = pieces(prefix_a)
    b, meta_b = pieces(prefix_b)

    def box_of(meta: dict, with_margin: bool) -> tuple[float, float, float, float]:
        (cx, cy), side = meta["field"]["centre"], meta["field"]["side"]
        half = side / 2 + (float(meta["field"].get("margin", 0.0)) if with_margin else 0.0)
        return (cx - half, cy - half, cx + half, cy + half)

    boxes = [box_of(meta_a, region == "saved"), box_of(meta_b, region == "saved")]
    # the region is the intersection: what the smaller network holds of the larger
    box = (max(boxes[0][0], boxes[1][0]), max(boxes[0][1], boxes[1][1]), min(boxes[0][2], boxes[1][2]), min(boxes[0][3], boxes[1][3]))
    return {
        "a": {"prefix": prefix_a, "field": meta_a["field"], "pieces": int(len(a))},
        "b": {"prefix": prefix_b, "field": meta_b["field"], "pieces": int(len(b))},
        "region": region,
        "box": list(box),
        "tolerance_mm": TOLERANCE,
        "a_in_b": one_way(a, b, box),
        "b_in_a": one_way(b, a, box),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("a")
    parser.add_argument("b")
    parser.add_argument("out")
    parser.add_argument("--region", default="saved", choices=("saved", "field"))
    args = parser.parse_args()
    result = compare(args.a, args.b, args.region)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(result, indent=1) + "\n")
    for way in ("a_in_b", "b_in_a"):
        r = result[way]
        print(way, "pieces", r["pieces"], "without", r.get("without_the_same_piece"), "other lumen", r.get("with_another_lumen"), "other label", r.get("with_another_kind_bed_or_role"), "| inside um", r.get("pieces_without_a_partner: um inside the edge of the region (least, median, 90 %, most)"), "| by bed", {k: v["without"] for k, v in r.get("by_bed (pieces that are not drawn)", {}).items()}, "drawn", r.get("drawn_vessels", {}).get("without"))


if __name__ == "__main__":
    main()

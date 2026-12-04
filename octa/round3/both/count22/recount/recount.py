"""Recount, with code of my own, of the superficial bed that state G or state D holds and state A
does not, in the 6 mm field at the fovea of three eyes.  Reads the saved networks only (parquet
and json); imports nothing of the prototype, of the colleague or of the outside checker.

usage: recount.py KEEP_DIR OUT.json EYE [EYE ...]
"""
import json
import sys

import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

NM_PER_MM = 1.0e6
SUPERFICIAL = 1
CAPILLARY = 3


def load(keep: str, state: str, eye: int) -> dict:
    prefix = f"{keep}/{state}_e{eye}_f6"
    nodes = pd.read_parquet(prefix + "_nodes.parquet")
    seg = pd.read_parquet(prefix + "_segments.parquet")
    meta = json.load(open(prefix + ".json"))
    xyz = nodes[["x", "y", "depth"]].to_numpy(dtype=float)
    a = seg["a"].to_numpy()
    b = seg["b"].to_numpy()
    pa, pb = xyz[a], xyz[b]
    ka = np.rint(pa * NM_PER_MM).astype(np.int64)
    kb = np.rint(pb * NM_PER_MM).astype(np.int64)
    # the two ends in one order, so that the direction of a piece does not matter
    gt = (ka[:, 0] > kb[:, 0]) | (
        (ka[:, 0] == kb[:, 0])
        & ((ka[:, 1] > kb[:, 1]) | ((ka[:, 1] == kb[:, 1]) & (ka[:, 2] > kb[:, 2])))
    )
    lo = np.where(gt[:, None], kb, ka)
    hi = np.where(gt[:, None], ka, kb)
    keys = pd.DataFrame(np.hstack([lo, hi]), columns=[f"k{i}" for i in range(6)])
    keys_xy = keys[["k0", "k1", "k3", "k4"]]
    return {
        "meta": meta,
        "pa": pa,
        "pb": pb,
        "ka": ka,
        "kb": kb,
        "keys": keys,
        "keys_xy": keys_xy,
        "bed": seg["bed"].to_numpy(),
        "kind": seg["kind"].to_numpy(),
        "role": seg["role"].to_numpy(),
        "n_nodes": len(nodes),
        "n_segments": len(seg),
        "finite": bool(np.isfinite(xyz).all()),
    }


def has_partner(keys: pd.DataFrame, other: pd.DataFrame) -> np.ndarray:
    """One truth value per row of keys: is there a row of other with the same two ends."""
    cols = list(keys.columns)
    right = other.drop_duplicates().assign(_there=True)
    merged = keys.merge(right, how="left", on=cols)
    assert len(merged) == len(keys)
    return merged["_there"].fillna(False).to_numpy(dtype=bool)


def point_segment_distance(p: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Distance of the point(s) p from the segments a-b (rows), in the dimension of the arrays."""
    d = b - a
    dd = np.einsum("ij,ij->i", d, d)
    t = np.einsum("ij,ij->i", p - a, d) / np.where(dd > 0, dd, 1.0)
    t = np.clip(np.where(dd > 0, t, 0.0), 0.0, 1.0)
    return np.linalg.norm(a + t[:, None] * d - p, axis=1)


def fraction_inside(a2: np.ndarray, b2: np.ndarray, centre: np.ndarray, radius: float) -> np.ndarray:
    """The fraction of each plane segment a2-b2 that lies inside the circle."""
    d = b2 - a2
    f = a2 - centre
    qa = np.einsum("ij,ij->i", d, d)
    qb = 2.0 * np.einsum("ij,ij->i", f, d)
    qc = np.einsum("ij,ij->i", f, f) - radius**2
    out = np.zeros(len(a2))
    point = qa <= 0
    out[point & (qc < 0)] = 1.0
    disc = qb**2 - 4.0 * qa * qc
    ok = (~point) & (disc > 0)
    root = np.sqrt(np.where(ok, disc, 0.0))
    safe = np.where(qa > 0, qa, 1.0)
    t0 = np.clip((-qb - root) / (2.0 * safe), 0.0, 1.0)
    t1 = np.clip((-qb + root) / (2.0 * safe), 0.0, 1.0)
    out[ok] = (t1 - t0)[ok]
    return out


def nearest_piece_distance(points: np.ndarray, net: dict, choose: np.ndarray, k: int = 24) -> np.ndarray:
    """Distance (3D, mm) of every point from the nearest of the chosen pieces of a network."""
    pa, pb = net["pa"][choose], net["pb"][choose]
    if len(points) == 0:
        return np.zeros(0)
    tree = cKDTree(0.5 * (pa + pb))
    k = min(k, len(pa))
    _, idx = tree.query(points, k=k)
    idx = idx.reshape(len(points), k)
    best = np.full(len(points), np.inf)
    for j in range(k):
        best = np.minimum(best, point_segment_distance(points, pa[idx[:, j]], pb[idx[:, j]]))
    return best


def take(holder: dict, other: dict, fovea: np.ndarray, which: str) -> dict:
    """What the holder has in the superficial bed and the other state has not."""
    bed1 = holder["bed"] == SUPERFICIAL
    partner_any = has_partner(holder["keys"], other["keys"])
    partner_bed1 = has_partner(holder["keys"], other["keys"][other["bed"] == SUPERFICIAL])
    partner_xy = has_partner(holder["keys_xy"], other["keys_xy"])
    pa, pb = holder["pa"], holder["pb"]
    length3 = np.linalg.norm(pb - pa, axis=1)
    length2 = np.linalg.norm(pb[:, :2] - pa[:, :2], axis=1)
    middle = 0.5 * (pa[:, :2] + pb[:, :2])
    r_middle = np.linalg.norm(middle - fovea, axis=1)
    r_near = point_segment_distance(fovea[None, :], pa[:, :2], pb[:, :2])

    def count(gone: np.ndarray) -> dict:
        n = int(gone.sum())
        out = {
            "pieces": n,
            "total_mm": float(length3[gone].sum()),
            "total_mm_in_the_plane": float(length2[gone].sum()),
            "within_1mm_mm": float(length3[gone & (r_middle < 1.0)].sum()),
            "within_1_5mm_mm": float(length3[gone & (r_middle < 1.5)].sum()),
            "within_1mm_mm_cut_at_the_circle": float(
                (length3[gone] * fraction_inside(pa[gone, :2], pb[gone, :2], fovea, 1.0)).sum()
            ),
            "within_1_5mm_mm_cut_at_the_circle": float(
                (length3[gone] * fraction_inside(pa[gone, :2], pb[gone, :2], fovea, 1.5)).sum()
            ),
            "pieces_within_1mm": int((gone & (r_middle < 1.0)).sum()),
            "nearest_point_mm": float(r_near[gone].min()) if n else None,
            "nearest_middle_mm": float(r_middle[gone].min()) if n else None,
            "by_kind_pieces": {
                str(k): int((gone & (holder["kind"] == k)).sum()) for k in np.unique(holder["kind"][gone])
            },
            "by_role_pieces": {
                str(k): int((gone & (holder["role"] == k)).sum()) for k in np.unique(holder["role"][gone])
            },
        }
        return out

    gone = bed1 & ~partner_any
    result = {"which": which, "main (bed 1, no partner among all pieces, ends x y depth)": count(gone)}
    result["variant: partner must be of bed 1"] = count(bed1 & ~partner_bed1)
    result["variant: ends matched in x and y only"] = count(bed1 & ~partner_xy)
    result["variant: capillaries of bed 1 only (kind 3)"] = count(gone & (holder["kind"] == CAPILLARY))

    # parts: what hangs together through shared ends among the pieces that are gone
    idx = np.flatnonzero(gone)
    parts = []
    if len(idx):
        ends = np.vstack([holder["ka"][idx], holder["kb"][idx]])
        _, node_of = np.unique(ends, axis=0, return_inverse=True)
        node_of = np.asarray(node_of).ravel()
        na, nb = node_of[: len(idx)], node_of[len(idx) :]
        n_nodes = int(node_of.max()) + 1
        graph = coo_matrix((np.ones(len(idx)), (na, nb)), shape=(n_nodes, n_nodes))
        n_parts, label = connected_components(graph, directed=False)
        piece_part = label[na]
        for part in range(n_parts):
            mine = idx[piece_part == part]
            pts = np.vstack([pa[mine, :2], pb[mine, :2]])
            diff = pts[:, None, :] - pts[None, :, :] if len(pts) <= 1500 else None
            across = float(np.sqrt((diff**2).sum(-1)).max()) if diff is not None else None
            w = length3[mine]
            parts.append(
                {
                    "mm": float(w.sum()),
                    "pieces": int(len(mine)),
                    "x": float((middle[mine, 0] * w).sum() / w.sum()),
                    "y": float((middle[mine, 1] * w).sum() / w.sum()),
                    "nearest_point_mm": float(r_near[mine].min()),
                    "mm_within_1mm": float(w[r_middle[mine] < 1.0].sum()),
                    "mm_within_1_5mm": float(w[r_middle[mine] < 1.5].sum()),
                    "across_mm (largest distance of two of its nodes, in the plane)": across,
                }
            )
        parts.sort(key=lambda p: p["nearest_point_mm"])
    result["parts"] = len(parts)
    result["parts_with_a_piece_within_1mm"] = [p for p in parts if p["mm_within_1mm"] > 0]
    result["parts_whose_nearest_point_is_within_1mm"] = sum(p["nearest_point_mm"] < 1.0 for p in parts)
    result["nearest_parts"] = parts[:4]

    # a second look that does not rest on the ends: how far is a piece that is gone from the nearest
    # piece of the other state (its two ends and its middle; 3D)?  A vessel that is only cut at other
    # places, or whose ends moved by a rounding, would lie on a piece of the other state.
    far = np.zeros(len(idx))
    for pts in (pa[idx], pb[idx], 0.5 * (pa[idx] + pb[idx])):
        far = np.maximum(far, nearest_piece_distance(pts, other, np.ones(other["n_segments"], bool)))
    lg = length3[idx]
    rm = r_middle[idx]
    result["second look: distance of what is gone from the nearest piece of the other state"] = {
        "mm_of_pieces_lying_within_1nm_of_a_piece_of_the_other": float(lg[far <= 1e-6].sum()),
        "mm_within_0.1um": float(lg[far <= 1e-4].sum()),
        "mm_within_1um": float(lg[far <= 1e-3].sum()),
        "mm_farther_than_1um": float(lg[far > 1e-3].sum()),
        "mm_farther_than_5um": float(lg[far > 5e-3].sum()),
        "within_1mm_of_the_fovea: mm_farther_than_1um": float(lg[(far > 1e-3) & (rm < 1.0)].sum()),
        "within_1mm_of_the_fovea: mm_within_1um": float(lg[(far <= 1e-3) & (rm < 1.0)].sum()),
        "within_1.5mm_of_the_fovea: mm_farther_than_1um": float(lg[(far > 1e-3) & (rm < 1.5)].sum()),
        "median_distance_um": float(np.median(far) * 1e3) if len(idx) else None,
        "least_distance_um": float(far.min() * 1e3) if len(idx) else None,
    }
    return result


def bed_of_state(net: dict, fovea: np.ndarray) -> dict:
    bed1 = net["bed"] == SUPERFICIAL
    pa, pb = net["pa"][bed1], net["pb"][bed1]
    length3 = np.linalg.norm(pb - pa, axis=1)
    r_middle = np.linalg.norm(0.5 * (pa[:, :2] + pb[:, :2]) - fovea, axis=1)
    kind = net["kind"][bed1]
    keys = net["keys"][bed1]
    return {
        "segments": net["n_segments"],
        "nodes": net["n_nodes"],
        "all_coordinates_finite": net["finite"],
        "bed1_pieces": int(bed1.sum()),
        "bed1_mm": float(length3.sum()),
        "bed1_mm_capillaries_only": float(length3[kind == CAPILLARY].sum()),
        "bed1_mm_within_1mm": float(length3[r_middle < 1.0].sum()),
        "bed1_mm_within_1_5mm": float(length3[r_middle < 1.5].sum()),
        "bed1_pieces_by_kind": {str(k): int((kind == k).sum()) for k in np.unique(kind)},
        "bed1_pieces_with_the_ends_of_another_piece": int(keys.duplicated().sum()),
        "bed1_pieces_of_no_length": int((length3 <= 0).sum()),
        "largest_distance_of_a_middle_from_the_field_centre_along_an_axis_mm": float(
            np.abs(0.5 * (net["pa"][:, :2] + net["pb"][:, :2])).max()
        ),
    }


def describe(meta: dict) -> dict:
    wiring = meta["growth"]["wiring"]
    return {
        "seed": meta["seed"],
        "field": meta["field"],
        "fovea": meta["anat"]["fovea"],
        "bed0": meta["growth"]["bed0"],
        "wiring": {
            k: wiring.get(k)
            for k in (
                "rule",
                "reach_mm",
                "wide_reach_mm",
                "bed0_in_the_graph",
                "left_standing_on_no_way_in_what_is_saved",
                "left_standing_on_no_way_in_the_built_box",
            )
        },
    }


def main() -> None:
    keep, out_path = sys.argv[1], sys.argv[2]
    eyes = [int(e) for e in sys.argv[3:]]
    out = {}
    for eye in eyes:
        nets = {s: load(keep, s, eye) for s in "DAG"}
        foveas = {s: tuple(nets[s]["meta"]["anat"]["fovea"]) for s in "DAG"}
        fields = {s: json.dumps(nets[s]["meta"]["field"], sort_keys=True) for s in "DAG"}
        assert len(set(foveas.values())) == 1 and len(set(fields.values())) == 1, (foveas, fields)
        assert all(nets[s]["meta"]["seed"] == eye for s in "DAG")
        fovea = np.array(foveas["A"], dtype=float)
        rec = {
            "fovea_read_from_the_description": list(foveas["A"]),
            "states": {s: describe(nets[s]["meta"]) for s in "DAG"},
            "bed": {s: bed_of_state(nets[s], fovea) for s in "DAG"},
            "G_not_A": take(nets["G"], nets["A"], fovea, "G holds and A does not"),
            "D_not_A": take(nets["D"], nets["A"], fovea, "D holds and A does not"),
            "A_not_G": take(nets["A"], nets["G"], fovea, "A holds and G does not"),
            "A_not_D": take(nets["A"], nets["D"], fovea, "A holds and D does not"),
            "D_not_G": take(nets["D"], nets["G"], fovea, "D holds and G does not"),
        }
        out[str(eye)] = rec
        print("eye", eye, "done", flush=True)
    json.dump(out, open(out_path, "w"), indent=1)


if __name__ == "__main__":
    main()

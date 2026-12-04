"""Is the capillary bed the same where the trees are the same? A 3 mm field far from the fovea of one eye under U, S, B*.

    octa/macula/bounded/build/py.sh code/tt_far.py find SEED        where, among a list of centres fixed here, the drawn
                                                                   vessels of the three node tables are the same rows
                                                                   -> work/far_find_<SEED>.json
    octa/macula/bounded/build/py.sh code/tt_far.py compare SEED     the three networks built there (tt_network.py --far),
                                                                   piece for piece -> work/far_compare_<SEED>.json

The closing stages act near the fovea only, but they move tissue between vessels, so a trunk far away can carry another
flow and be drawn with another lumen. `find` therefore does not assume a place: for each centre of CENTRES it takes the
rows of the three node tables whose segment (row and its parent) touches the field with its margin and asks whether they
are the same segments (both ends to 1e-9 mm, type, radius to 1e-12 mm). `compare` reads the three networks of the first
centre where they are (roots farU, farS, farBs) and compares what the renderer reads of them: by round 2's checksum
(which holds the numbering of the nodes) and, numbering apart, the sorted list of pieces (both ends in x, y, depth, the
radius, kind and bed).
"""
from __future__ import annotations

import json
import pickle
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tt_paths as tp  # noqa: E402

import numpy as np  # noqa: E402

FAR = ("farU", "farS", "farBs")
# centres tried, in this order (mm; fovea at the origin, disc at positive x): nasal of the disc first, where no vessel feeds the macula
CENTRES = [(8.0, 0.0), (7.5, 3.0), (7.5, -3.0), (6.0, 5.5), (6.0, -5.5), (0.0, 7.5), (0.0, -7.5), (-7.0, 4.5), (-7.0, -4.5), (-8.0, 0.0)]
REACH = tp.SIDE_MM / 2 + tp.MARGIN


def segments_in(nodes, centre: tuple[float, float]) -> np.ndarray:  # noqa: ANN001
    x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
    parent = nodes["parent"].to_numpy().astype(int)
    has = parent >= 0
    px, py = x[np.maximum(parent, 0)], y[np.maximum(parent, 0)]
    near = has & (np.minimum(np.abs(x - centre[0]), np.abs(px - centre[0])) <= REACH + 0.5) & (np.minimum(np.abs(y - centre[1]), np.abs(py - centre[1])) <= REACH + 0.5)
    rows = np.c_[x, y, px, py, nodes["radius"].to_numpy(float), nodes["vtype"].to_numpy(float), nodes["flow"].to_numpy(float)][near]
    return rows[np.lexsort(rows.T[::-1])]


def find(seed: int) -> None:
    tables = {}
    for root in FAR:
        with open(tp.WORK / "eyes" / root / f"eye{seed}.pkl", "rb") as handle:
            tables[root] = pickle.load(handle)[1]
    out = {"seed": seed, "rows_of_the_node_table": {r: int(len(t)) for r, t in tables.items()}, "centres": []}
    for centre in CENTRES:
        seg = {r: segments_in(t, centre) for r, t in tables.items()}
        counts = {r: int(len(s)) for r, s in seg.items()}
        same = {r: bool(seg[r].shape == seg["farU"].shape and np.array_equal(seg[r][:, :6], seg["farU"][:, :6])) for r in FAR[1:]}
        same_flow = {r: bool(same[r] and np.array_equal(seg[r][:, 6], seg["farU"][:, 6])) for r in FAR[1:]}
        # segment by segment: every segment of U is paired with the nearest of the other table (both ends); rows in sorted order cannot be compared once a last digit differs
        from scipy.spatial import cKDTree

        matched = {}
        for r in FAR[1:]:
            distance, index = cKDTree(seg[r][:, :4]).query(seg["farU"][:, :4])
            matched[r] = {"segments_of_U_with_no_segment_within_1_um": int((distance > 1e-3).sum()), "largest_distance_of_a_pair_mm": float(distance.max()),
                          "pairs_that_differ_at_all": int((distance > 0).sum()), "largest_radius_difference_um": float(1000 * np.abs(seg[r][index, 4] - seg["farU"][:, 4]).max()),
                          "largest_flow_difference": float(np.abs(seg[r][index, 6] - seg["farU"][:, 6]).max()), "pairs_of_another_type": int((seg[r][index, 5] != seg["farU"][:, 5]).sum()),
                          "each_segment_paired_once": bool(len(set(index.tolist())) == len(index) == len(seg[r]))}
        near = {r: bool(m["segments_of_U_with_no_segment_within_1_um"] == 0 and m["each_segment_paired_once"] and m["largest_radius_difference_um"] < 1e-6 and m["pairs_of_another_type"] == 0) for r, m in matched.items()}
        out["centres"].append({"centre": list(centre), "segments": counts, "the_same_segments_as_U_to_the_last_bit": same, "and_the_same_flow": same_flow, "paired_with_U": matched,
                               "the_same_vessels_within_1_um_with_the_same_radius": near})
        print(f"centre {centre}: segments {counts}; to the last bit the same as U: {same}; paired: " + "; ".join(
            f"{r}: {m['segments_of_U_with_no_segment_within_1_um']} unpaired, {m['pairs_that_differ_at_all']} pairs differ, largest {1e6 * m['largest_distance_of_a_pair_mm']:.3f} nm, radius {m['largest_radius_difference_um']:.2e} um, "
            f"flow {m['largest_flow_difference']:.2e}" for r, m in matched.items()))
    # the centre where the three tables are nearest to each other (no table is the other to the last bit anywhere: see the log)
    fit = [c for c in out["centres"] if all(c["the_same_vessels_within_1_um_with_the_same_radius"].values()) and c["segments"]["farU"] > 200
           and all(m["largest_flow_difference"] == 0.0 for m in c["paired_with_U"].values())]
    chosen = min(fit, key=lambda c: max(m["largest_distance_of_a_pair_mm"] for m in c["paired_with_U"].values())) if fit else None
    out["chosen"] = chosen["centre"] if chosen else None
    (tp.WORK / f"far_find_{seed}.json").write_text(json.dumps(out, indent=1))
    print("chosen:", out["chosen"])


def compare(seed: int) -> None:
    import pandas as pd

    out: dict = {"seed": seed, "roots": {}}
    keys = {}
    for root in FAR:
        prefix = tp.WORK / "networks" / root / tp.DESIGN / f"e{seed}_far"
        nodes, segments = pd.read_parquet(f"{prefix}_nodes.parquet"), pd.read_parquet(f"{prefix}_segments.parquet")
        record = json.loads((tp.WORK / "records" / root / f"far_{tp.DESIGN}_{seed}.json").read_text())
        index = {int(v): i for i, v in enumerate(nodes.index.to_numpy())}
        xyz = nodes[["x", "y", "depth"]].to_numpy(float)
        a = np.array([index[int(v)] for v in segments["a"].to_numpy()])
        b = np.array([index[int(v)] for v in segments["b"].to_numpy()])
        # a piece is written with its lower end first (by x, then y, then depth), so that the direction of a piece does not count
        swap =(xyz[a][:, 0] > xyz[b][:, 0]) | ((xyz[a][:, 0] == xyz[b][:, 0]) & (xyz[a][:, 1] > xyz[b][:, 1])) | ((xyz[a][:, 0] == xyz[b][:, 0]) & (xyz[a][:, 1] == xyz[b][:, 1]) & (xyz[a][:, 2] > xyz[b][:, 2]))
        p, q = np.where(swap[:, None], xyz[b], xyz[a]), np.where(swap[:, None], xyz[a], xyz[b])
        rows = np.c_[p, q, segments["radius"].to_numpy(float), segments["kind"].to_numpy(float), segments["bed"].to_numpy(float)]
        rows = rows[np.lexsort(rows.T[::-1])]
        keys[root] = rows
        kind = segments["kind"].to_numpy()
        out["roots"][root] = {"centre": record["centre"], "nodes": int(len(nodes)), "pieces": int(len(segments)), "capillary_pieces": int((kind == 3).sum()), "artery_or_vein_pieces": int((kind != 3).sum()),
                              "checksum_of_what_the_renderer_reads": record["content_sha256"]}
    from scipy.spatial import cKDTree

    u = keys["farU"]
    for root in FAR[1:]:
        k = keys[root]
        row = out["roots"][root]
        row["the_same_checksum_as_U"] = row["checksum_of_what_the_renderer_reads"] == out["roots"]["farU"]["checksum_of_what_the_renderer_reads"]
        row["the_same_pieces_as_U_to_the_last_bit_numbering_apart"] = bool(k.shape == u.shape and np.array_equal(k, u))
        # piece by piece: every piece of U is paired with the nearest piece of the other network (both ends in x, y and depth)
        distance, index = cKDTree(k[:, :6]).query(u[:, :6])
        back, _ = cKDTree(u[:, :6]).query(k[:, :6])
        row["paired_with_U"] = {
            "pieces_of_U": int(len(u)), "pieces_here": int(len(k)),
            "pieces_of_U_with_no_piece_within_1_nm": int((distance > 1e-6).sum()), "pieces_of_U_with_no_piece_within_1_um": int((distance > 1e-3).sum()),
            "pieces_here_with_no_piece_of_U_within_1_nm": int((back > 1e-6).sum()), "pieces_here_with_no_piece_of_U_within_1_um": int((back > 1e-3).sum()),
            "largest_distance_of_a_pair_nm": float(1e6 * distance.max()), "pairs_that_differ_at_all": int((distance > 0).sum()),
            "pairs_within_1_um_with_another_radius": int(((distance <= 1e-3) & (np.abs(k[index, 6] - u[:, 6]) > 1e-12)).sum()),
            "pairs_within_1_um_of_another_kind_or_bed": int(((distance <= 1e-3) & ((k[index, 7] != u[:, 7]) | (k[index, 8] != u[:, 8]))).sum()),
            "capillary_pieces_of_U_with_no_piece_within_1_um": int(((distance > 1e-3) & (u[:, 7] == 3)).sum()),
        }
        near = distance <= 1e-3
        relative = np.abs(k[index, 6] - u[:, 6])[near] / u[:, 6][near]
        row["paired_with_U"].update(
            share_of_the_pieces_of_U_with_a_piece_within_1_um=float(near.mean()),
            radius_of_pairs_within_1_um={"largest_relative_difference": float(relative.max()), "median_relative_difference_of_those_that_differ": float(np.median(relative[relative > 0])) if (relative > 0).any() else 0.0,
                                         "pairs_that_differ_by_more_than_1_percent": int((relative > 0.01).sum()), "pairs_that_differ_by_more_than_1_in_a_million": int((relative > 1e-6).sum())},
            length_of_U_mm={"all": float(np.linalg.norm(u[:, 3:6] - u[:, 0:3], axis=1).sum()), "with_no_piece_within_1_um": float(np.linalg.norm(u[:, 3:6] - u[:, 0:3], axis=1)[~near].sum())},
        )
    (tp.WORK / f"far_compare_{seed}.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"find": find, "compare": compare}[sys.argv[1]](int(sys.argv[2]))

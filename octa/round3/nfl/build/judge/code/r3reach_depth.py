"""Round 3, judge A: how far inside does a missing surrounding change a field?

    python r3reach_depth.py PREFIX_SMALL_BOX PREFIX_DEFAULT OUT.json

PREFIX_SMALL_BOX is a field built with less tissue round what it saves (halo H; its description names it);
PREFIX_DEFAULT the same field built by default. Pieces are matched as in `same_tissue.py` (the round 2 judge's:
both ends to 1 nm; lumen to 1e-9 mm; kind, bed, role), both ways, over what both save. For every piece
that has no partner, another lumen or another label, the distance of its middle from the edge of the BUILT
box of the smaller build is taken (H + its distance inside the saved edge): a change at that distance means
that the rules reach at least that far. Reported: the counts in steps of 0.1 mm of that distance, by bed (the
nerve fibre bed, which is round 1's, apart), and the farthest. With H = 0 the count beyond 1.0 mm is what a
default build (halo 1.0 mm) gets wrong inside what it saves.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

import same_tissue as st

KEYS = ["x0", "y0", "z0", "x1", "y1", "z1"]
EDGES = np.round(np.arange(0.0, 2.01, 0.1), 2)


def changed(a, b, box):
    x0, y0, x1, y1 = box
    inside = ((a["mx"] >= x0) & (a["mx"] <= x1) & (a["my"] >= y0) & (a["my"] <= y1)).to_numpy()
    s = a[inside].reset_index(drop=True)
    dist, index = cKDTree(b[KEYS].to_numpy()).query(s[KEYS].to_numpy(), distance_upper_bound=1e-3)
    found = dist <= st.TOLERANCE
    partner = b.iloc[np.minimum(index, len(b) - 1)].reset_index(drop=True)
    lumen = found & (np.abs(partner["radius"].to_numpy() - s["radius"].to_numpy()) > 1e-9)
    label = found & ((partner["kind"].to_numpy() != s["kind"].to_numpy()) | (partner["bed"].to_numpy() != s["bed"].to_numpy()) | (partner["role"].to_numpy() != s["role"].to_numpy()))
    to_edge = np.minimum.reduce([s["mx"].to_numpy() - x0, x1 - s["mx"].to_numpy(), s["my"].to_numpy() - y0, y1 - s["my"].to_numpy()])
    return s, ~found, lumen, label, to_edge


def main() -> None:
    small, default, out_path = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    a, meta_a = st.pieces(small)
    b, meta_b = st.pieces(default)
    halo = float(meta_a["built"]["halo"])
    (cx, cy), side, margin = meta_a["field"]["centre"], meta_a["field"]["side"], float(meta_a["field"].get("margin", 0.0))
    half = side / 2 + margin
    box = (cx - half, cy - half, cx + half, cy + half)
    result: dict = {"small": small, "default": default, "halo_of_the_smaller_build_mm": halo, "halo_of_the_default_build_mm": float(meta_b["built"]["halo"]), "saved_box": list(box), "bins_mm_from_the_edge_of_the_built_box": EDGES.tolist()}
    for name, (p, q) in (("pieces_of_the_smaller_build", (a, b)), ("pieces_of_the_default_build", (b, a))):
        s, lost, lumen, label, to_edge = changed(p, q, box)
        depth = halo + to_edge
        drawn = (s["role"] == 0).to_numpy()
        nfl = (s["bed"] == 0).to_numpy() & ~drawn
        grown = ~drawn & ~nfl
        entry: dict = {"pieces": int(len(s))}
        for group, mask in (("grown beds and vessels between beds", grown), ("nerve fibre bed", nfl), ("drawn vessels", drawn)):
            for what, m in (("without the same piece", lost), ("another lumen", lumen), ("another label", label)):
                sel = mask & m
                entry[f"{group}: {what}"] = {
                    "count": int(sel.sum()),
                    "farthest_mm_from_the_edge_of_the_built_box": float(depth[sel].max()) if sel.any() else None,
                    "counts_by_0.1mm": np.histogram(depth[sel], bins=EDGES)[0].tolist() if sel.any() else None,
                    "beyond_0.6_0.8_1.0_1.2_mm": [int((sel & (depth > v)).sum()) for v in (0.6, 0.8, 1.0, 1.2)],
                    "by_bed": {st.BEDS.get(int(k), str(k)): int((sel & (s["bed"] == k).to_numpy()).sum()) for k in sorted(s["bed"][sel].unique())} if sel.any() else {},
                    "farthest_examples (x, y, bed, mm from the edge of the built box)": [[round(float(s["mx"][i]), 4), round(float(s["my"][i]), 4), int(s["bed"][i]), round(float(depth[i]), 3)] for i in np.flatnonzero(sel)[np.argsort(-depth[sel])[:4]]],
                }
        result[name] = entry
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=1) + "\n")
    for name in ("pieces_of_the_smaller_build", "pieces_of_the_default_build"):
        e = result[name]
        print(name, "| grown: without", e["grown beds and vessels between beds: without the same piece"]["count"], "farthest", e["grown beds and vessels between beds: without the same piece"]["farthest_mm_from_the_edge_of_the_built_box"],
              "beyond 0.6/0.8/1.0/1.2", e["grown beds and vessels between beds: without the same piece"]["beyond_0.6_0.8_1.0_1.2_mm"],
              "| lumen", e["grown beds and vessels between beds: another lumen"]["count"], "farthest", e["grown beds and vessels between beds: another lumen"]["farthest_mm_from_the_edge_of_the_built_box"], "beyond", e["grown beds and vessels between beds: another lumen"]["beyond_0.6_0.8_1.0_1.2_mm"],
              "| nerve fibre bed: without", e["nerve fibre bed: without the same piece"]["count"], "farthest", e["nerve fibre bed: without the same piece"]["farthest_mm_from_the_edge_of_the_built_box"], "beyond", e["nerve fibre bed: without the same piece"]["beyond_0.6_0.8_1.0_1.2_mm"])


if __name__ == "__main__":
    main()

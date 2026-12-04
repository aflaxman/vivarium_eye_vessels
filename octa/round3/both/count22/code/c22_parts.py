"""count22: ALL parts of the superficial bed that one state holds and A does not, and what of each lies within 1.0 and 1.5 mm.

    c22_parts.py OUT.json D=PREFIX A=PREFIX G=PREFIX

Written for the count on the 22 judging eyes; it stands beside cn_take.py and replaces none of its numbers. The pieces are
chosen as cn_take.py chooses them (cn_lib.load, give_ids, only_in; without a partner and not "the same vessel cut otherwise";
not drawn; bed 1); "within" is by the MIDDLE of a piece and "nearest" by the nearest point of its axis in the plane, as there.
What it adds: every part with its place and size (cn_take.py keeps the six largest and the nearest one), the length of each
part within 1.0 and 1.5 mm, the same lengths with every piece CUT at the circle (so that the rule of the middle can be
judged), the length by rings of 0.1 mm out to 1.5 mm, and how much superficial bed each state holds within 1.0 and 1.5 mm.
It also writes OUT.verdict (one line: mm within 1 mm against G plus against D, the nearest piece of either, mm within 1.5 mm
of both) for the queue, which decides with it whose networks are kept.
"""
import json
import sys

import numpy as np

import cn_lib as L

out = sys.argv[1]
nets = {k: L.load(v) for k, v in (a.split("=", 1) for a in sys.argv[2:])}
L.give_ids(list(nets.values()))
RADII = (1.0, 1.5)


def inside(pa: np.ndarray, pb: np.ndarray, radius: float) -> np.ndarray:
    """The share of each piece (its axis from pa to pb, in the plane) that lies nearer to the fovea than `radius`."""
    d = pb - pa
    aa = (d * d).sum(axis=1)
    bb = 2.0 * (pa * d).sum(axis=1)
    cc = (pa * pa).sum(axis=1) - radius**2
    share = np.zeros(len(pa))
    upright = aa < 1e-24
    share[upright] = (cc[upright] < 0).astype(float)
    disc = bb**2 - 4.0 * aa * cc
    go = ~upright & (disc > 0)
    root = np.sqrt(disc[go])
    t0 = np.clip((-bb[go] - root) / (2.0 * aa[go]), 0.0, 1.0)
    t1 = np.clip((-bb[go] + root) / (2.0 * aa[go]), 0.0, 1.0)
    share[go] = t1 - t0
    return share


def one(first: str, second: str) -> dict:
    f, s = nets[first], nets[second]
    lonely, cut = L.only_in(f, s)
    gone = lonely & ~cut
    idx = np.flatnonzero(gone & ~f["drawn"] & (f["bed"] == 1))
    ln = f["len3"][idx]
    r = np.hypot(f["mx"][idx], f["my"][idx])
    pa, pb = L.ends3(f, idx)
    near = L.point_segment(np.zeros((len(idx), 2)), pa[:, :2], pb[:, :2]) if len(idx) else np.zeros(0)
    cut_at = {rad: (inside(pa[:, :2], pb[:, :2], rad) * ln if len(idx) else np.zeros(0)) for rad in RADII}
    rows = []
    for p in L.parts(f, idx):
        at = np.searchsorted(idx, p["idx"])
        assert np.array_equal(idx[at], p["idx"])
        row = L.strip(p)
        row["pieces_whose_middle_is_within_1mm"] = int((r[at] < 1.0).sum())
        for rad in RADII:
            row[f"mm_within_{rad:g}mm (middle of the piece)"] = round(float(ln[at][r[at] < rad].sum()), 4)
            row[f"mm_within_{rad:g}mm (pieces cut at the circle)"] = round(float(cut_at[rad][at].sum()), 4)
        row["farthest_middle_of_a_piece_mm"] = round(float(r[at].max()), 4)
        rows.append(row)
    rows.sort(key=lambda d: d["nearest_to_fovea_mm"])
    block = {"pieces": int(len(idx)), "parts": len(rows), "mm": round(float(ln.sum()), 4), "mm_field_proper": round(float(ln[f["proper"][idx]].sum()), 4),
             "nearest_to_the_fovea_mm": round(float(near.min()), 4) if len(idx) else None,
             "nearest_middle_of_a_piece_mm": round(float(r.min()), 4) if len(idx) else None}
    for rad in RADII:
        block[f"mm_within_{rad:g}mm (middle of the piece)"] = round(float(ln[r < rad].sum()), 4)
        block[f"mm_within_{rad:g}mm (pieces cut at the circle)"] = round(float(cut_at[rad].sum()), 4)
        block[f"parts_with_a_piece_within_{rad:g}mm (middle)"] = int(sum(1 for row in rows if row[f"mm_within_{rad:g}mm (middle of the piece)"] > 0))
        block[f"parts_that_reach_within_{rad:g}mm (nearest point)"] = int(sum(1 for row in rows if row["nearest_to_fovea_mm"] < rad))
    edges = np.round(np.arange(0.0, 1.5001, 0.1), 1)
    hist = np.histogram(r, bins=edges, weights=ln)[0]
    block["mm_by_ring_of_0.1mm (middle)"] = {f"{lo:g} to {hi:g}": round(float(v), 4) for lo, hi, v in zip(edges[:-1], edges[1:], hist) if v > 0}
    block["all_parts (nearest first)"] = rows
    return block


res = {"seed": nets["A"]["meta"]["seed"], "field": nets["A"]["meta"]["field"], "superficial_bed_by_state": {}, "pairs": {}}
for k, n in nets.items():
    sel = np.flatnonzero(~n["drawn"] & (n["bed"] == 1))
    rr = np.hypot(n["mx"][sel], n["my"][sel])
    qa, qb = L.ends3(n, sel)
    res["superficial_bed_by_state"][k] = {"mm_in_what_is_saved": round(float(n["len3"][sel].sum()), 3), "mm_within_1mm (middle)": round(float(n["len3"][sel][rr < 1.0].sum()), 3),
                                          "mm_within_1.5mm (middle)": round(float(n["len3"][sel][rr < 1.5].sum()), 3),
                                          "nearest_piece_to_the_fovea_mm": round(float(L.point_segment(np.zeros((len(sel), 2)), qa[:, :2], qb[:, :2]).min()), 4)}
for first in ("G", "D"):
    if first in nets:
        res["pairs"][f"in {first} and not in A"] = one(first, "A")
json.dump(res, open(out, "w"), indent=1)
blocks = list(res["pairs"].values())
w1 = sum(b["mm_within_1mm (middle of the piece)"] for b in blocks)
w15 = sum(b["mm_within_1.5mm (middle of the piece)"] for b in blocks)
nearest = min((b["nearest_to_the_fovea_mm"] for b in blocks if b["nearest_to_the_fovea_mm"] is not None), default=99.0)
with open(out + ".verdict", "w") as handle:
    handle.write(f"{w1:.4f} {nearest:.4f} {w15:.4f}\n")
for k, b in res["pairs"].items():
    print(res["seed"], k, "| superficial mm", b["mm"], "parts", b["parts"], "| within 1 mm", b["mm_within_1mm (middle of the piece)"], "(cut at the circle", b["mm_within_1mm (pieces cut at the circle)"],
          ") | within 1.5 mm", b["mm_within_1.5mm (middle of the piece)"], "| nearest", b["nearest_to_the_fovea_mm"])

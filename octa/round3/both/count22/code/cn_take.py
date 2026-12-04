"""Task 1: what one state holds and another does not, piece by piece, in what is saved.

    cn_take.py OUT.json NAME=PREFIX NAME=PREFIX [...]      (names D, A, G; every ordered pair with A is compared)
"""
import json
import sys

import numpy as np

import cn_lib as L

out = sys.argv[1]
pairs = [a.split("=", 1) for a in sys.argv[2:]]
nets = {k: L.load(v) for k, v in pairs}
L.give_ids(list(nets.values()))
res = {"field": nets["A"]["meta"]["field"], "seed": nets["A"]["meta"]["seed"], "length_mm_in_what_is_saved": {}, "pairs": {}}
for k, n in nets.items():
    nd = ~n["drawn"]
    res["length_mm_in_what_is_saved"][k] = {L.BEDS[b]: round(float(n["len3"][nd & (n["bed"] == b)].sum()), 3) for b in range(5)}
    res["length_mm_in_what_is_saved"][k]["links (role 11)"] = round(float(n["len3"][n["role"] == L.LINK].sum()), 3)
    res["length_mm_in_what_is_saved"][k]["superficial, field proper"] = round(float(n["len3"][nd & (n["bed"] == 1) & n["proper"]].sum()), 3)
    res["length_mm_in_what_is_saved"][k]["drawn"] = round(float(n["len3"][n["drawn"]].sum()), 3)
    b0 = np.flatnonzero(nd & (n["bed"] == 0))
    lk = np.flatnonzero(n["role"] == L.LINK)
    for name_, idx_ in (("nearest piece of bed 0 to the fovea, mm", b0), ("nearest link (role 11) to the fovea, mm", lk)):
        if len(idx_):
            pa_, pb_ = L.ends3(n, idx_)
            res["length_mm_in_what_is_saved"][k][name_] = round(float(L.point_segment(np.zeros((len(idx_), 2)), pa_[:, :2], pb_[:, :2]).min()), 4)


def one(first: str, second: str) -> dict:
    f, s = nets[first], nets[second]
    lonely, cut = L.only_in(f, s)
    gone = lonely & ~cut
    row = {"pieces_without_a_partner": int(lonely.sum()), "of_them_the_same_vessel_cut_otherwise": int(cut.sum()), "mm_cut_otherwise": round(float(f["len3"][cut].sum()), 4),
           "drawn_pieces_without_a_partner": int((gone & f["drawn"]).sum())}
    nd = ~f["drawn"]
    for b in range(5):
        m = gone & nd & (f["bed"] == b)
        total = float(f["len3"][nd & (f["bed"] == b)].sum())
        row[L.BEDS[b]] = {"pieces": int(m.sum()), "mm": round(float(f["len3"][m].sum()), 4), "mm_field_proper": round(float(f["len3"][m & f["proper"]].sum()), 4),
                          "share_of_the_bed_in_what_is_saved_%": round(100 * float(f["len3"][m].sum()) / max(total, 1e-12), 4)}
    for b, label in ((1, "superficial"), (0, "nerve fibre layer")):
        if b == 0 and "D" in (first, second):
            continue  # round 1's bed and the mended bed are two beds: a difference piece by piece says nothing
        idx = np.flatnonzero(gone & nd & (f["bed"] == b))
        ps = L.parts(f, idx)
        r = np.hypot(f["mx"][idx], f["my"][idx])
        pa, pb = L.ends3(f, idx)
        near = L.point_segment(np.zeros((len(idx), 2)), pa[:, :2], pb[:, :2]) if len(idx) else np.zeros(0)
        ln = f["len3"][idx]
        block = {"parts": len(ps), "mm": round(float(ln.sum()), 4),
                 "nearest_to_the_fovea_mm": round(float(near.min()), 4) if len(idx) else None,
                 "mm_within_1mm_of_the_fovea (middle of the piece)": round(float(ln[r < 1.0].sum()), 4), "mm_within_1.5mm": round(float(ln[r < 1.5].sum()), 4),
                 "mm_1.5_to_3mm": round(float(ln[(r >= 1.5) & (r < 3.0)].sum()), 4), "mm_beyond_3mm": round(float(ln[r >= 3.0].sum()), 4),
                 "widest_across_mm": round(max((p["across_mm"] for p in ps), default=0.0), 4), "widest_box_diagonal_mm (the stage's width)": round(max((p["box_diagonal_mm"] for p in ps), default=0.0), 4),
                 "parts_wider_than_0.5mm (box diagonal)": int(sum(1 for p in ps if p["box_diagonal_mm"] > 0.5)), "parts_wider_than_0.3mm (box diagonal)": int(sum(1 for p in ps if p["box_diagonal_mm"] > 0.3)),
                 "by_width (box diagonal): parts, mm": {f"{lo:g} to {hi:g}": [int(sum(1 for p in ps if lo < p["box_diagonal_mm"] <= hi)), round(float(sum(p["mm"] for p in ps if lo < p["box_diagonal_mm"] <= hi)), 3)] for lo, hi in ((0, 0.1), (0.1, 0.2), (0.2, 0.3), (0.3, 0.5), (0.5, 1.0), (1.0, 9.9))},
                 "nearest_part_to_the_fovea": L.strip(min(ps, key=lambda p: p["nearest_to_fovea_mm"])) if ps else None,
                 "largest_parts": [L.strip(p) for p in ps[:6]]}
        row[label + " parts"] = block
    return row


for first, second in (("D", "A"), ("A", "D"), ("G", "A"), ("A", "G"), ("D", "G"), ("G", "D")):
    if first in nets and second in nets:
        res["pairs"][f"in {first} and not in {second}"] = one(first, second)
json.dump(res, open(out, "w"), indent=1)
for k, v in res["pairs"].items():
    sp = v.get("superficial parts", {})
    print(k, "| superficial mm", v["superficial"]["mm"], "share %", v["superficial"]["share_of_the_bed_in_what_is_saved_%"], "parts", sp.get("parts"), "widest", sp.get("widest_box_diagonal_mm (the stage's width)"), "nearest to fovea", sp.get("nearest_to_the_fovea_mm"),
          "| bed 0 mm", v["nerve fibre layer"]["mm"], "| between", v["between beds"]["mm"], "| cut otherwise", v["of_them_the_same_vessel_cut_otherwise"])

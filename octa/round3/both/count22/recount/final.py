"""Last checks of my own: the 22 records beside the files they were read from, the records held
against themselves, the ring from 1.0 to 1.5 mm, and the blind ends of the kept networks.

usage: final.py KEEP_DIR RECORDS.json COLLEAGUE_REC_DIR CHECKER_REC_DIR
"""
import json
import os
import sys

import numpy as np
import pandas as pd

keep, records_path, own, checker = sys.argv[1:5]
rec = json.load(open(records_path))
eyes = {e["eye"]: e for e in rec["eyes"]}
order = sorted(eyes)

print("=== 1. the 22 records beside the files of counts they were read from ===")
bad = 0
for eye in order:
    e = eyes[eye]
    folder = own if e["built_by_me"] else checker
    path = f"{folder}/take/e{eye}_f6.json"
    if not os.path.exists(path):
        print("   eye", eye, "no file", path)
        bad += 1
        continue
    t = json.load(open(path))
    for pair, key in (("in G and not in A", "G_not_A"), ("in D and not in A", "D_not_A")):
        sp = t["pairs"][pair]["superficial parts"]
        su = t["pairs"][pair]["superficial"]
        want = (su["mm"], sp["mm_within_1mm_of_the_fovea (middle of the piece)"], sp["mm_within_1.5mm"], sp["nearest_to_the_fovea_mm"], sp["parts"], su["pieces"],
                su["share_of_the_bed_in_what_is_saved_%"])
        c = e[key]
        got = (c["total_mm"], c["within_1mm_mm"], c["within_1_5mm_mm"], c["nearest_mm"], c["parts"], c["pieces"], c["share_of_the_superficial_bed_in_what_is_saved_%"])
        if want != got:
            bad += 1
            print("   eye", eye, key, "differs:", want, got)
    for s in "DAG":
        if t["length_mm_in_what_is_saved"][s]["superficial"] != e["superficial_bed_mm_in_what_is_saved"][s]:
            bad += 1
            print("   eye", eye, "bed of", s, "differs")
print("records that differ from their files:", bad, "of", len(order), "eyes x 2 comparisons x 7 numbers and 3 beds")

print()
print("=== 2. the records held against themselves (17 built eyes) ===")
bad = 0
for eye in order:
    e = eyes[eye]
    for key in ("G_not_A", "D_not_A"):
        c = e[key]
        if "mm_by_ring_of_0.1mm" not in c:
            continue
        rings = {tuple(float(x) for x in k.split(" to ")): v for k, v in c["mm_by_ring_of_0.1mm"].items()}
        in1 = sum(v for (lo, hi), v in rings.items() if hi <= 1.0 + 1e-9)
        parts1 = sum(p["mm_within_1mm (middle of the piece)"] for p in c["parts_within_1mm"])
        near_parts = min((p["nearest_to_fovea_mm"] for p in c["parts_within_1_5mm"]), default=None)
        flags = []
        if abs(in1 - c["within_1mm_mm"]) > 2e-4:
            flags.append(f"rings below 1.0 give {in1:.4f}, not {c['within_1mm_mm']}")
        if abs(parts1 - c["within_1mm_mm"]) > 2e-4:
            flags.append(f"parts give {parts1:.4f}, not {c['within_1mm_mm']}")
        if (c["within_1mm_mm"] > 0) and not (c["nearest_mm"] < 1.0):
            flags.append("something within 1.0 but the nearest piece is not")
        if near_parts is not None and c["nearest_mm"] < 1.5 and abs(near_parts - c["nearest_mm"]) > 1e-4:
            flags.append(f"nearest of the parts {near_parts}, not {c['nearest_mm']}")
        sh = 100 * c["within_1mm_mm"] / c["superficial_bed_within_1mm_in_the_state_that_holds_it_mm"]
        if abs(sh - c["share_of_the_superficial_bed_within_1mm_%"]) > 2e-3:
            flags.append(f"share {sh:.4f}, not {c['share_of_the_superficial_bed_within_1mm_%']}")
        if flags:
            bad += 1
            print("   eye", eye, key, flags)
print("comparisons with a contradiction:", bad)

print()
print("=== 3. between 1.0 and 1.5 mm (the middle of a piece) ===")
for key in ("G_not_A", "D_not_A"):
    ring = {e: round(eyes[e][key]["within_1_5mm_mm"] - eyes[e][key]["within_1mm_mm"], 4) for e in order}
    have = [e for e in order if ring[e] > 0]
    print(key, "eyes with anything between 1.0 and 1.5:", len(have), "none in", [e for e in order if ring[e] <= 0],
          "mean", round(sum(ring.values()) / 22, 4), "most", max(ring.items(), key=lambda kv: kv[1]))
ring_either = [e for e in order if any(eyes[e][k]["within_1_5mm_mm"] - eyes[e][k]["within_1mm_mm"] > 1e-9 for k in ("G_not_A", "D_not_A"))]
print("either, between 1.0 and 1.5:", len(ring_either), "none in", [e for e in order if e not in ring_either])
print("5 of 22 =", round(5 / 22, 4), "; 7 of 22 =", round(7 / 22, 4), "; 1 of 14 =", round(1 / 14, 4))
print("the stage's eleven eyes and the checker's six, which hold something within 1.0 against G / against D:")
checker_eyes = [6929, 6802, 6804, 6931, 6932, 6930]
for name, group in (("the checker's six", checker_eyes),):
    print("  ", name, [(e, eyes[e]["G_not_A"]["within_1mm_mm"], eyes[e]["D_not_A"]["within_1mm_mm"]) for e in group])

print()
print("=== 4. blind ends in the kept networks (a node that one piece only reaches), away from the cut edge ===")
for eye in (6930, 6934, 6935):
    for s in "DAG":
        prefix = f"{keep}/{s}_e{eye}_f6"
        nodes = pd.read_parquet(prefix + "_nodes.parquet")
        seg = pd.read_parquet(prefix + "_segments.parquet")
        a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
        deg = np.bincount(np.concatenate([a, b]), minlength=len(nodes))
        xy = nodes[["x", "y"]].to_numpy()
        inner = np.abs(xy).max(axis=1) < 3.3
        role, bed = seg["role"].to_numpy(), seg["bed"].to_numpy()
        out = {}
        for end in (a, b):
            m = (deg[end] == 1) & inner[end]
            for r, bd in zip(role[m], bed[m]):
                out[(int(bd), int(r))] = out.get((int(bd), int(r)), 0) + 1
        r1 = np.linalg.norm(xy, axis=1)
        near = {}
        for end in (a, b):
            m = (deg[end] == 1) & (r1[end] < 1.5) & (bed == 1) & (role != 0)
            near["bed 1, within 1.5 mm of the fovea"] = near.get("bed 1, within 1.5 mm of the fovea", 0) + int(m.sum())
        print(f"eye {eye} state {s}: nodes of no piece {int((deg == 0).sum())}; blind ends by (bed, role): {dict(sorted(out.items()))}; {near}")

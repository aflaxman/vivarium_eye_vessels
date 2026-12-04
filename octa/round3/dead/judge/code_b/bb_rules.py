"""Judge B: the rule tests in one place (work/rules_b.json and a short text on the screen)."""
import glob
import json
import re
from pathlib import Path

import numpy as np

J = Path(__file__).resolve().parent.parent
W, N = J / "work", J / "nets" / "combined"
out: dict = {}

# 1. piece by piece
cmp: dict = {}
for path in sorted(glob.glob(str(W / "rules" / "*_combined_*.json"))):
    name = Path(path).stem
    r = json.loads(Path(path).read_text())
    row = {}
    for way in ("a_in_b", "b_in_a"):
        e = r.get(way, {})
        row[way] = [e.get("pieces"), e.get("without_the_same_piece"), e.get("with_another_lumen"), e.get("with_another_kind_bed_or_role")]
    cmp[name] = row
out["piece_by_piece"] = cmp
kinds: dict = {}
for name, row in cmp.items():
    kind = name.split("_")[0] + ("_" + name.split("_")[-1] if name.split("_")[-1] in ("field", "saved") else "")
    k = kinds.setdefault(kind, {"comparisons": 0, "pieces_least": 10**9, "pieces_most": 0, "without": 0, "lumen": 0, "label": 0, "eyes": set()})
    k["comparisons"] += 1
    k["eyes"].add(re.search(r"combined_(\d+)", name).group(1))
    for way in ("a_in_b", "b_in_a"):
        p, a, b, c = row[way]
        if p is None:
            continue
        k["pieces_least"], k["pieces_most"] = min(k["pieces_least"], p), max(k["pieces_most"], p)
        k["without"] += a or 0; k["lumen"] += b or 0; k["label"] += c or 0
for k in kinds.values():
    k["eyes"] = sorted(k["eyes"])
out["piece_by_piece_summary"] = kinds

# 2. bytes
delivered = {}
for line in (W / "md5_delivered_combined_before.txt").read_text().splitlines():
    h, f = line.split()
    delivered[f] = h
builds = {Path(p).name.replace(".build.json", ""): json.loads(Path(p).read_text()) for p in sorted(glob.glob(str(N / "*.build.json")))}
bytes_ = {}
for name, target in (("6001_fovea3", "eye6001_3mm_fovea"), ("6001_fovea3_hash4242", "eye6001_3mm_fovea"), ("6001_fovea6", "eye6001_6mm_fovea")):
    if name in builds:
        b = builds[name]
        bytes_[name] = {"pythonhashseed": b["pythonhashseed"], "same_as_delivered": {s: b["md5"][s] == delivered.get(target + s) for s in ("_nodes.parquet", "_segments.parquet", "_layers.npz")}}
out["bytes"] = bytes_

# 3. cost
cost: dict = {}
for name, b in builds.items():
    if not b.get("halo_is_default", True):
        continue
    kind = {3.0: "3 mm", 4.0: "4 mm", 6.0: "6 mm"}.get(b["side"], str(b["side"]))
    c = cost.setdefault(kind, {"seconds": [], "mb": []})
    c["seconds"].append(b["seconds_make"]); c["mb"].append(b["peak_memory_mb"])
out["cost"] = {k: {"fields": len(v["seconds"]), "seconds_least": min(v["seconds"]), "seconds_median": float(np.median(v["seconds"])), "seconds_most": max(v["seconds"]), "peak_mb_most": max(v["mb"])} for k, v in cost.items()}

# 4. the removal's own record in every field built here, and in the delivered ones
left, otherwise, shares = [], [], []
for path in sorted(glob.glob(str(N / "*.json"))) + sorted(glob.glob(str(J.parents[1] / "combined" / "networks" / "eye*.json"))):
    if path.endswith(".build.json"):
        continue
    try:
        w = json.loads(Path(path).read_text())["growth"]["wiring"]
    except Exception:
        continue
    meta = json.loads(Path(path).read_text())
    if abs(float(meta["built"]["halo"]) - 1.0) > 1e-9:
        continue
    ls = w.get("left_standing_on_no_way_in_what_is_saved", {})
    left.append((Path(path).stem, ls.get("pieces"), ls.get("mm")))
    chk = w.get("what_is_saved_decided_otherwise_with_a_box_smaller_by_mm", {})
    otherwise.append((Path(path).stem, {k: v["pieces"] for k, v in chk.items()}))
    shares.append((Path(path).stem, w.get("share_of_the_length_not_drawn_in_what_is_saved"), w.get("widest_branch_taken_out_mm"), w.get("tips_left_bare")))
out["removal_record"] = {"fields": len(left), "left_standing_pieces_total": int(sum(x[1] or 0 for x in left)), "fields_with_left_standing": [x for x in left if x[1]],
                         "decided_otherwise_total": int(sum(sum(d.values()) for _, d in otherwise)), "fields_decided_otherwise": [x for x in otherwise if sum(x[1].values())],
                         "share_taken_out_of_what_is_saved": {"least": min(s[1] for s in shares), "mean": float(np.mean([s[1] for s in shares])), "most": max(s[1] for s in shares)},
                         "widest_branch_taken_out_mm_most": max(s[2] for s in shares), "tips_left_bare_total": int(sum(s[3] or 0 for s in shares))}

# 5. reach
reach = {}
for path in sorted(glob.glob(str(W / "reach" / "combined_*.json"))):
    r = json.loads(Path(path).read_text())
    name = Path(path).stem.replace("combined_", "")
    row = {"halo": r["halo_of_the_smaller_build_mm"]}
    for side in ("pieces_of_the_smaller_build", "pieces_of_the_default_build"):
        e = r[side]
        for group in ("grown beds and vessels between beds", "nerve fibre bed", "drawn vessels"):
            for what in ("without the same piece", "another lumen", "another label"):
                x = e[f"{group}: {what}"]
                if x["count"]:
                    key = f"{group}: {what}"
                    old = row.get(key, [0, 0.0])
                    row[key] = [max(old[0], x["count"]), max(old[1], x["farthest_mm_from_the_edge_of_the_built_box"])]
    reach[name] = row
out["reach"] = reach
if (W / "prune_reach.json").exists():
    pr = json.loads((W / "prune_reach.json").read_text())
    out["removal_by_its_own_check"] = {seed: {k.split(" ")[0]: v["pieces"] for k, v in e["by_cut"].items()} for seed, e in pr.items()}
(W / "rules_b.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
print(json.dumps({k: out[k] for k in ("piece_by_piece_summary", "bytes", "cost", "removal_record")}, default=float))
print("reach:")
for name, row in reach.items():
    print(" ", name, {k.replace("grown beds and vessels between beds", "grown").replace("nerve fibre bed", "nfl").replace("without the same piece", "piece").replace("another ", ""): v for k, v in row.items()})
print("removal by its own check:", json.dumps(out.get("removal_by_its_own_check")))

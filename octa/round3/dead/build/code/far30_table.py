"""Stage "dead": the table of the share of tissue far from every centre line (far30/e*.json).   python far30_table.py B"""
import glob, json, os, sys
import numpy as np
B = sys.argv[1]
recs = {int(os.path.basename(f)[1:5]): json.load(open(f)) for f in sorted(glob.glob(B + "/far30/e*.json"))}
eyes = sorted(recs)
lines = ["| view | region | share of the tissue farther than 30 um from the nearest centre line: BEFORE (delivered), mean +- SD of the eyes (least to most) | with the ORDER alone | AFTER (mended) | "
         "farther than 50 um: before -> after | farther than 75 um: before -> after |", "|" + "---|" * 7]
tok = {"F30_N": str(len(eyes)), "F30_EYES": ", ".join(map(str, eyes))}
for view in ("superficial", "all beds"):
    for region in ("ring 0.5 to 1.5 mm from the fovea", "ring 1.5 to 3.0 mm from the fovea", "the 6 mm field"):
        def col(state, key):
            return np.array([100 * recs[e]["views"][view][state][region][key] for e in eyes])
        cells = []
        for state in ("before", "order", "after"):
            v = col(state, "share_beyond_30um")
            cells.append(f"{v.mean():.2f} +- {v.std(ddof=1) if len(v) > 1 else 0:.2f} % ({v.min():.2f} to {v.max():.2f})")
        b50, a50 = col("before", "share_beyond_50um"), col("after", "share_beyond_50um")
        b75, a75 = col("before", "share_beyond_75um"), col("after", "share_beyond_75um")
        lines.append(f"| {view} | {region} | " + " | ".join(cells) + f" | {b50.mean():.2f} -> {a50.mean():.2f} % | {b75.mean():.3f} -> {a75.mean():.3f} % |")
        key = ("S" if view == "superficial" else "A") + {"ring 0.5 to 1.5 mm from the fovea": "RING", "ring 1.5 to 3.0 mm from the fovea": "OUTER", "the 6 mm field": "FIELD"}[region]
        tok["F30_" + key + "_BEFORE"] = cells[0]
        tok["F30_" + key + "_AFTER"] = cells[2]
open(B + "/design_parts/far30.md", "w").write("\n".join(lines) + "\n")
json.dump(tok, open(B + "/work/far30_tokens.json", "w"), indent=1)
print("\n".join(lines)); print(tok)

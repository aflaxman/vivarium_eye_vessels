"""(second agent) The superficial parts that only order first holds (= what order after takes more), by their width, eye by eye and field by field
(rec/flowstat/F_e*_FIELD.json, jb_flowstat.py).   python jc_partsum.py"""
import glob, json, os
from pathlib import Path
import numpy as np
J = Path(__file__).resolve().parent.parent
FN = {"f3": "3 mm at the fovea", "m4": "4 mm about (0.5, 0)", "f6": "6 mm at the fovea", "d45": "4.5 mm about the nerve head"}
keys = ["0 to 0.1 mm", "0.1 to 0.2 mm", "0.2 to 0.3 mm", "0.3 to 0.5 mm", "0.5 to 1 mm", "1 to 9.9 mm"]
print("| field | eye | parts | superficial bed in them, mm (in what is saved) | under 0.1 mm across: parts (mm) | 0.1 to 0.2 | 0.2 to 0.3 | 0.3 to 0.5 | 0.5 to 1 | the widest, mm across (mm of bed) |")
print("|---|---|---|---|---|---|---|---|---|---|")
for fld in ("f3", "m4", "f6", "d45"):
    tot = {k: [] for k in keys}; n_parts, mm_all, wide = [], [], []
    for p in sorted(glob.glob(str(J / "rec" / "flowstat" / f"F_e*_{fld}.json"))):
        r = json.load(open(p)); o = r.get("pieces_that_the_other_network_does_not_hold", {}).get("superficial_parts")
        if not o:
            continue
        eye = os.path.basename(p).split("_e")[1].split("_")[0]
        bw = o["by_width"]; big = max(o["largest"], key=lambda d: d["across_mm"]) if o["largest"] else None
        print(f"| {FN[fld]} | {eye} | {o['parts']} | {o['mm']:.1f} | " + " | ".join(f"{bw[k][0]} ({bw[k][1]:.1f})" for k in keys[:5]) + f" | {big['across_mm']:.2f} ({big['mm']:.1f})" + (f"; over 1 mm: {bw[keys[5]][0]}" if bw[keys[5]][0] else "") + " |")
        for k in keys:
            tot[k].append(bw[k][0])
        n_parts.append(o["parts"]); mm_all.append(o["mm"]); wide.append(bw[keys[3]][0] + bw[keys[4]][0] + bw[keys[5]][0])
    if n_parts:
        print(f"| {FN[fld]} | mean of {len(n_parts)} eyes (least to most) | {np.mean(n_parts):.1f} ({min(n_parts)} to {max(n_parts)}) | {np.mean(mm_all):.1f} ({min(mm_all):.1f} to {max(mm_all):.1f}) | " + " | ".join(f"{np.mean(tot[k]):.1f}" for k in keys[:5]) + f" | parts wider than 0.3 mm per field: {np.mean(wide):.1f} ({min(wide)} to {max(wide)}) |")

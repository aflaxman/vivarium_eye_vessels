"""The rows of the pattern that the mend could move, by the second judge's code, on the 4 mm field about (0.5, 0): python rows_table.py ROWS_DIR [OUT.json]
delivered: the copy with bed0 "before", dead_wide "leave" (the prototype as delivered); nobed0: without bed 0, the old removal; mended: the frozen copy."""
import glob, json, os, sys
import numpy as np
folder = sys.argv[1]
data = {}
for p in sorted(glob.glob(f"{folder}/e*_*.json")):
    if p.endswith(".build.json"):
        continue
    eye, v = os.path.basename(p)[1:-5].split("_")
    m = json.load(open(p))
    if "nasal" not in m:
        continue
    b = json.load(open(p.replace(".json", ".build.json")))
    data.setdefault(v, {})[eye] = (m, b)
BEDS = ("superficial", "intermediate", "deep")
def rows_of(m, b):
    r = {}
    for bed in BEDS:
        r[f"length at 2 mm nasal, {bed} (mm/mm2)"] = m["nasal"]["1mm"]["beds"][bed]["capillaries_by_calibre_mm_per_mm2"]
        r[f"length in the ring 0.5 to 1.4 mm, {bed} (mm/mm2)"] = m["basic"]["parafoveal_ring_0.5_to_1.4mm"]["beds"][bed]["capillaries_by_calibre_mm_per_mm2"]
        loops = m["nasal"]["loops_1mm"][bed]["round1_rule_wall_to_wall"]
        r[f"loop area wall to wall at 2 mm nasal, {bed} (um2)"] = loops["mean_um2"]
        r[f"closedness wall to wall at 2 mm nasal, {bed}"] = loops["closedness"]
        f = b.get("flow", {}).get("field_proper", {}).get(bed)
        if f:
            r[f"share of length below a tenth of the mean speed, {bed} (field proper)"] = f["share_of_length_below_a_tenth_of_the_mean"]
            r[f"mean red-cell speed, {bed} (mm/s, field proper)"] = f["mean_speed_mm_s"]
        big = b.get("judge", {}).get("ends_and_islands", {}).get("share_of_a_bed_in_its_largest_connected_part (the bed's own vessels, field proper)", {}).get(bed)
        if big is not None:
            r[f"share of the bed in its largest connected part, {bed}"] = big
    r["ring 0.5 to 1.4 mm, three beds: share of length below a tenth of the mean speed"] = b.get("flow", {}).get("ring_three_beds_below_a_tenth")
    r["length taken out of what is saved, % of the length not drawn"] = 100 * b["wiring"]["share_of_the_length_not_drawn_in_what_is_saved"]
    r["vessels on no way in the field proper (judge B)"] = b.get("judge", {}).get("both_sides", {}).get("on_no_way_from_an_artery_to_a_vein")
    r["tips of drawn vessels left bare (built box)"] = b["wiring"].get("tips_left_bare")
    return r
table = {v: {eye: rows_of(*mb) for eye, mb in d.items()} for v, d in data.items()}
names = list(next(iter(next(iter(table.values())).values())))
eyes8 = [e for e in ("6001", "6002", "6003", "6004", "6005", "6006", "6007", "6008") if all(e in table.get(v, {}) for v in ("delivered", "mended"))]
print(f"eyes {eyes8}: mean +- SD of the eyes\n")
print("| row | delivered (round 1's bed 0 in the graph, bound 0.5 mm) | mended (no bed 0, bound 1.0 mm) | largest change in one eye |")
print("|---|---|---|---|")
out = {}
for n in names:
    a = np.array([table["delivered"][e].get(n, np.nan) for e in eyes8], float)
    c = np.array([table["mended"][e].get(n, np.nan) for e in eyes8], float)
    d = c - a
    k = int(np.nanargmax(np.abs(d))) if np.isfinite(d).any() else 0
    print(f"| {n} | {np.nanmean(a):.4g} +- {np.nanstd(a):.3g} | {np.nanmean(c):.4g} +- {np.nanstd(c):.3g} | {d[k]:+.3g} (eye {eyes8[k]}) |")
    out[n] = dict(delivered=[float(v) for v in a], mended=[float(v) for v in c])
for eye in ("6002", "6911", "6904"):
    if all(eye in table.get(v, {}) for v in ("delivered", "mended")):
        print(f"\neye {eye}: delivered / without bed 0, old removal / mended")
        for n in names:
            vals = [table[v][eye].get(n) if eye in table.get(v, {}) else None for v in ("delivered", "nobed0", "mended")]
            print(f"  {n}: " + " / ".join("-" if x is None else f"{x:.4g}" for x in vals))
if len(sys.argv) > 2:
    json.dump(dict(eyes=eyes8, rows=out, by_eye=table), open(sys.argv[2], "w"), indent=1)

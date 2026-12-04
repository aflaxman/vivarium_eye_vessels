"""The numbers of the six eyes from the harness's results and the plan checks, as small markdown tables.

    python collect.py > work/out/six_eyes.md
"""
import json
from pathlib import Path
import numpy as np
M = Path(__file__).resolve().parents[2]
O = M / "work" / "out"
H = M.parent / "harness"
eyes = [6001, 6002, 6003, 6004, 6101, 6102]
def load(path):
    return json.loads(Path(path).read_text()) if Path(path).exists() else None
res = {s: load(O / ("final_6001.json" if s == 6001 else f"quick_{s}.json")) for s in eyes}
spec = {s: load(H / "out" / "bed_generator_6001.json" if s == 6001 else O / f"specquick_{s}.json") for s in eyes}
chk = {s: load(O / f"check_plan_{s}.json") for s in eyes}
C = ("0.60", "0.80", "1.00", "1.20")
def shots(d, device="angiovue_3mm", form="VL"):
    return d["pictures"]["devices"][device][form]
def row(d, key, nd=3):
    if d is None: return "-"
    v = [s["rows"].get(key) for s in shots(d)]; v = [x for x in v if x is not None]
    return f"{np.mean(v):.{nd}f}" if v else "-"
def circ(d, group, key, which=C, nd=1):
    if d is None: return "-"
    out = []
    for c in which:
        v = [s[group][key][c] for s in shots(d)]
        out.append(f"{np.mean(v):.{nd}f}".rstrip("0").rstrip(".") if nd else f"{np.mean(v):.0f}")
    return " / ".join(out)
def table(title, head, rows):
    print(f"\n### {title}\n")
    print("| " + " | ".join(head) + " |")
    print("|" + "---|" * len(head))
    for r in rows:
        print("| " + " | ".join(str(c) for c in r) + " |")
K1 = "closed share at the cut that leaves 15 mm/mm2 of line"
K2 = "share of the line in links at 14 mm/mm2"
K3 = "largest piece, share of the line, at 15 mm/mm2"
K4 = "alignment between strands (300 um blocks, 0.3 W)"
K5 = "length of line at 0.5 W (mm/mm2)"
head = ["eye", "network", "closed share at 15 mm/mm2", "links at 14 mm/mm2", "largest piece", "length of line at 0.5 W", "alignment", "stand out, 0.6 / 0.8 / 1.0 / 1.2 mm", "spokes", "straight radial lines", "bright lines at 0.5 of the plateau", "at 0.6"]
rows = [["real (ROSE-1 training, 30 scans)", "-", "0.089 (0.035)", "0.312 (0.026)", "0.110 (0.042)", "7.6 (1.3)", "0.187 (0.105)", "5.3 / 10.1 / 12.4 / 13.7", "0.8 / 1.7 / 2.7 / 4.0", "0.5 / 0.7 / 1.6 / 2.1", "9.5 / 15.2 / 18.2 / 20.0", "5.6 / 10.4 / 12.7 / 14.9"]]
for s in eyes:
    for name, d in (("as specified", spec[s]), ("branches", res[s])):
        if d is None: continue
        n = len(shots(d))
        rows.append([f"{s}" + (" (not tuned on)" if s > 6100 else ""), f"{name} ({n} acq.)", row(d, K1), row(d, K2), row(d, K3), row(d, K5, 1), row(d, K4), circ(d, "spokes", "stand_out"), circ(d, "spokes", "spokes"), circ(d, "mycount", "spokes"), circ(d, "mycount", "T 0.50"), circ(d, "mycount", "T 0.60")])
table("Pictures, AngioVue 3 mm, form VL: the bed generator as specified and the design, eye by eye", head, rows)
# means over the six eyes, paired
def val(d, key):
    v = [s["rows"].get(key) for s in shots(d)]; v = [x for x in v if x is not None]
    return float(np.mean(v)) if v else np.nan
def cval(d, group, key, c="1.20"):
    return float(np.mean([s[group][key][c] for s in shots(d)]))
both = [s for s in eyes if spec[s] is not None and res[s] is not None]
if both:
    rows = []
    for label, fn in (("closed share at 15 mm/mm2", lambda d: val(d, K1)), ("links at 14 mm/mm2", lambda d: val(d, K2)), ("largest piece", lambda d: val(d, K3)), ("alignment", lambda d: val(d, K4)),
                      ("stand out on the 1.2 mm circle", lambda d: cval(d, "spokes", "stand_out")), ("stand out on the 0.8 mm circle", lambda d: cval(d, "spokes", "stand_out", "0.80")),
                      ("spokes on the 1.2 mm circle", lambda d: cval(d, "spokes", "spokes")), ("spokes on the 1.0 mm circle", lambda d: cval(d, "spokes", "spokes", "1.00")),
                      ("straight radial lines on the 1.2 mm circle", lambda d: cval(d, "mycount", "spokes")),
                      ("bright lines at 0.5 on the 1.2 mm circle", lambda d: cval(d, "mycount", "T 0.50")), ("bright lines at 0.6 on the 1.2 mm circle", lambda d: cval(d, "mycount", "T 0.60"))):
        a = np.array([fn(spec[s]) for s in both]); b = np.array([fn(res[s]) for s in both])
        diff = b - a
        rows.append([label, f"{np.nanmean(a):.3g}", f"{np.nanmean(b):.3g}", f"{np.nanmean(diff):+.3g}", f"{np.nanstd(diff, ddof=1):.3g}", f"{int((diff < 0).sum())} of {len(both)}"])
    table(f"The same, mean over the {len(both)} eyes {both} (the difference eye by eye)", ["quantity", "as specified", "branches", "mean difference", "SD of the difference between eyes", "eyes in which the design is lower"], rows)
# network
head = ["eye", "network", "drawn in the ring by lumen: under 12 / 12 to 15 / 15 to 20 / 20 to 25 / 25 um and more (mm/mm2)", "drawn: all", "capillaries of the three beds in the slab", "kept length at 15 um (mm/mm2)", "artery-vein crossings among kept", "bifurcations: every branch kept / the parent kept", "kept length and crossings at 20 um", "kept across the 1.2 mm circle: arteries, veins", "twigs that leave a kept vessel per mm2: arterial / venous", "places on drawn arteries per mm2 (share under 15 um) / on veins"]
rows = [["published", "-", "-", "-", "-", "4.4 (ROSE-O); 2.8 (OCTA-500)", "17.2 +- 8.4; tolerance 10 to 28", "80.5 +- 18.5", "-", "-", "9 to 11.6 / 10 to 11", "-"]]
for s in eyes:
    for name, d in (("as specified", spec[s]), ("branches", res[s])):
        if d is None or "network" not in d: continue
        n = d["network"]; sl, lb, pl = n["slab"], n["labels"], n["places"]
        by = sl["drawn_by_lumen_mm_per_mm2"]
        rows.append([s, name, " / ".join(f"{by[k]:.2f}" for k in ("under 12", "12 to 15", "15 to 20", "20 to 25", "25 and more")), f"{sl['drawn_mm_per_mm2']:.2f}", f"{sl['capillaries_mm_per_mm2']:.1f}", f"{lb['kept_length_mm_per_mm2']:.2f}", lb["crossings_among_kept"],
                     f"{lb['bifurcations_all_branches_kept']} / {lb['bifurcations_parent_kept']}", f"{lb['kept_length_at_20um_mm_per_mm2']:.2f}; {lb['crossings_among_kept_at_20um']}", f"{lb['kept_across_1.2mm_arteries']}, {lb['kept_across_1.2mm_veins']}",
                     f"{lb['pathways_per_mm2_arterial']:.1f} / {lb['pathways_per_mm2_venous']:.1f}", f"{pl['arterial']['per_mm2']:.1f} ({pl['arterial']['share_on_drawn_vessels_under_15um']:.2f}) / {pl['venous']['per_mm2']:.1f} ({pl['venous']['share_on_drawn_vessels_under_15um']:.2f})"])
table("Network and labels, eye by eye (3 mm at the fovea; superficial slab)", head, rows)
# branching
head = ["eye", "network", "supplying vessels of 20 um and more: all; arterial", "side branches per mm of a supplying arteriole: drawn / of any kind", "forks per 1.2 mm: with a drawn branch / of any kind", "Strahler: dropped / at entry among drawn / with the network's own"]
rows = []
for s in eyes:
    for name, d in (("as specified", spec[s]), ("branches", res[s])):
        if d is None or "network" not in d: continue
        b = d["network"]["branching"]
        a = b.get("arterial", {})
        rows.append([s, name, json.dumps({k: v for k, v in b.get("both", {}).items()})[:0] or f"{b['both'].get('vessels', '-')}; {a.get('vessels', '-')}", "see table.md", "see table.md", "see table.md"])
print("\n(branching rows: in table.md)")
# the plan
head = ["eye", "seconds for the plan", "rows of 23.5 um and more / of them not in the plan", "kept rows as the node table to the last bit", "rows cut by a branch", "ends asked: arterial, venous", "refused (beside a vessel)", "joined by the second choice", "places where the waves were taken back", "crossings within a kind (exact count): arterial, venous", "tips per mm2 in the 3 mm field: arterial, venous", "last unbranched stretch (mm): median / 9 in 10 / longest, arterial", "blood of a tip (units): 1 in 10 / median / 9 in 10, arterial"]
rows = []
for s in eyes:
    c = chk[s]
    if c is None: continue
    p = c["plan"]; f = c["fundus"]; x = c["crossings_within_a_kind"]; b = c["branches_in_the_3_mm_field"]
    rows.append([s, c["seconds_branch_plan"], f"{f['rows_of_the_node_table_of_23.5_um_average_lumen_and_more']} / {f['of_them_not_in_the_plan']}", f["kept_rows_have_x_y_radius_and_kind_of_the_node_table_to_the_last_bit"], p["rows_cut_by_a_branch"],
                 f"{p['ends_asked']['arterial']}, {p['ends_asked']['venous']}", f"{p['refused']['arterial']['beside_a_vessel']}, {p['refused']['venous']['beside_a_vessel']}", f"{p['joined_by_their_second_choice']['arterial']}, {p['joined_by_their_second_choice']['venous']}",
                 f"{p['places_where_the_waves_were_taken_back']['arterial']}, {p['places_where_the_waves_were_taken_back']['venous']}", f"{x['arterial']['crossings']}, {x['venous']['crossings']}",
                 f"{b['arterial']['tips_per_mm2']:.1f}, {b['venous']['tips_per_mm2']:.1f}", " / ".join(f"{v:.2f}" for v in b["arterial"]["last_unbranched_stretch_mm: median, p90, longest"]), " / ".join(f"{v:.2f}" for v in b["arterial"]["flow_of_a_tip_units: p10, median, p90"])])
table("The plan of the eye (work/code/check_plan.py)", head, rows)
head = ["eye", "region", "kind", "kept rows", "flow now over flow of the node table: 1 in 20 / quarter / median / three quarters / 19 in 20", "rows within 25 %", "sum of flow x length, now over table", "tree pressure where the branches leave (mmHg, weighted by their blood): flows of the node table / flows now", "change of that pressure: 1 in 20 / median / 19 in 20 / largest"]
rows = []
for s in eyes:
    c = chk[s]
    if c is None: continue
    for region in ("3 mm field at the fovea", "6 mm field at the fovea"):
        for kind in ("arterial", "venous"):
            k = c["kept_rows_flow_and_pressure"][region][kind]
            pr = k.get("tree_pressure_where_they_leave_mmHg, weighted by their flow: with the flows of the node table; with the flows the kept rows carry now")
            ch = k.get("change_of_that_pressure_mmHg: p5, median, p95, largest fall or rise")
            rows.append([s, region, kind, k["kept_rows"], " / ".join(f"{v:.2f}" for v in k["flow_now_over_flow_of_the_node_table: p5, p25, median, p75, p95"]), f"{k['share_of_rows_within_25_percent']:.2f}", f"{k['sum_of_flow_times_length_now_over_table']:.2f}",
                         "-" if pr is None else f"{pr[0]:.1f} / {pr[1]:.1f}", "-" if ch is None else " / ".join(f"{v:+.1f}" for v in ch)])
table("What the kept rows carry, and at what pressure (Poiseuille along the kept rows, the judge's law; 62 mmHg at the arterial roots of the eye, 18 mmHg at the venous)", head, rows)
# rules
rows = []
d = res[6001]
if d and d.get("rules"):
    r = d["rules"]["rows"]
    worst_saved = max((c["saved"][w]["without_the_same_piece"] or 0) + (c["saved"][w]["with_another_lumen"] or 0) + (c["saved"][w]["with_another_kind_bed_or_role"] or 0) for c in d["rules"]["comparisons"] for w in ("smaller_in_larger", "larger_in_smaller"))
    rows.append([6001, "3 mm at the fovea, 4 mm about (0.5, 0), 3 mm about (0.137, -0.291); hash seeds 0, 4242, 11", r["pieces of the 3 mm field proper (3 mm at the fovea in 4 mm about (0.5, 0))"], r["largest count of differing pieces in a field proper, over all comparisons"], worst_saved])
for s in (6101, 6102):
    r = load(O / f"rules_{s}.json")
    if r:
        rr = r["rows"]
        worst_saved = max((c["saved"][w]["without_the_same_piece"] or 0) + (c["saved"][w]["with_another_lumen"] or 0) + (c["saved"][w]["with_another_kind_bed_or_role"] or 0) for c in r["comparisons"] for w in ("smaller_in_larger", "larger_in_smaller"))
        rows.append([s, "the same three fields", rr["pieces of the 3 mm field proper (3 mm at the fovea in 4 mm about (0.5, 0))"], rr["largest count of differing pieces in a field proper, over all comparisons"], worst_saved])
r = load(O / "rules_6001_6mm.json")
if r:
    worst = {reg: max((r[reg][w].get("without_the_same_piece") or 0) + (r[reg][w].get("with_another_lumen") or 0) + (r[reg][w].get("with_another_kind_bed_or_role") or 0) for w in ("a_in_b", "b_in_a")) for reg in ("field", "saved")}
    rows.append([6001, "3 mm at the fovea in 6 mm at the fovea (hash seed 77)", r["field"]["a_in_b"].get("pieces"), worst["field"], worst["saved"]])
for s in (6101, 6102):
    r = load(O / f"specrules_{s}.json")
    if r:
        rr = r["rows"]
        worst_saved = max((c["saved"][w]["without_the_same_piece"] or 0) + (c["saved"][w]["with_another_lumen"] or 0) + (c["saved"][w]["with_another_kind_bed_or_role"] or 0) for c in r["comparisons"] for w in ("smaller_in_larger", "larger_in_smaller"))
        rows.append([f"{s}, the bed generator AS SPECIFIED", "the same three fields", rr["pieces of the 3 mm field proper (3 mm at the fovea in 4 mm about (0.5, 0))"], rr["largest count of differing pieces in a field proper, over all comparisons"], worst_saved])
table("The same tissue in two fields (the judge's same_tissue.compare through the harness)", ["eye", "fields", "pieces of the smaller field proper", "largest count of differing pieces in a field proper", "over field and margin"], rows)
for s in (6001, 6101):
    r = load(O / f"reach_{s}.json")
    if r:
        print(f"\nReach test, eye {s} (plan with ends within 7.5 mm against plan with ends within 5.0 mm): " + "; ".join(f"within {k} mm: {v['rows']} rows ({v['branch_rows']} of branches), {v['rows_of_the_wide_plan_not_in_the_narrow']} + {v['rows_of_the_narrow_plan_not_in_the_wide']} differ" for k, v in r["within_mm"].items()))

"""The colleague's summary recomputed from the colleague's own per-eye results (results_judge.json):
does the prose follow from the tables? Nothing is measured here."""
import json, sys
from pathlib import Path
import statistics as st
B = Path(__file__).resolve().parent.parent.parent / "build"
r = json.loads((B / "results_judge.json").read_text())
V = ["U", "S", "S0", "Bm", "B0", "Bs"]
seeds = list(r)
def col(v, f):
    return [f(r[s][v]) for s in seeds]
def arg(vals, pick):
    w = pick(vals); return w, seeds[vals.index(w)]
print("eyes", len(seeds))
for v in V:
    n40 = col(v, lambda e: e["tail"]["nearest_ge40_mm"]); n60 = col(v, lambda e: e["tail"]["nearest_ge60_mm"])
    w08 = col(v, lambda e: e["tail"]["widest_within_0.8_um"]); w08u = col("U", lambda e: e["tail"]["widest_within_0.8_um"])
    n40u = col("U", lambda e: e["tail"]["nearest_ge40_mm"])
    c40 = col(v, lambda e: e["card"]["fovea_to_vessel_gt40um_dfd_tolerances_from_target"]); c60 = col(v, lambda e: e["card"]["fovea_to_vessel_gt60um_dfd_tolerances_from_target"])
    print(f"--- {v}")
    print(f" n40 mean {st.mean(n40):.3f} worst {arg(n40, min)} <0.6: {sum(x < 0.6 for x in n40)} <0.85: {sum(x < 0.85 for x in n40)}; largest |diff to U| {max(abs(a-b) for a, b in zip(n40, n40u)):.4f}; eyes >0.01 from U {sum(abs(a-b) > 0.01 for a, b in zip(n40, n40u))}")
    print(f" n60 mean {st.mean(n60):.3f} worst {arg(n60, min)} <0.6: {sum(x < 0.6 for x in n60)} <0.85: {sum(x < 0.85 for x in n60)}")
    print(f" w08 mean {st.mean(w08):.2f} max {arg(w08, max)} >=40: {sum(x >= 40 for x in w08)} >1.1U: {sum(a > 1.1*b for a, b in zip(w08, w08u))} max ratio to U {max(a/b for a, b in zip(w08, w08u)):.4f}")
    print(f" card40 < -2: {sum(x < -2 for x in c40)} {[s for s, x in zip(seeds, c40) if x < -2]}; < -1: {sum(x < -1 for x in c40)}; card60 < -2: {sum(x < -2 for x in c60)}")
    if v != "U":
        h = lambda k: sum(r[s][v]["held"]["within_2.4"][k] for s in seeds)
        ch = h("channels")
        print(f" held within 2.4: channels {ch} same parent {h('same_parent')} 1%: {100*h('flow_within_1pct')/ch:.1f} 10%: {100*h('flow_within_10pct')/ch:.1f} below photo {100*h('below_photo')/ch:.1f} below row {100*h('below_row')/ch:.1f} new {h('new_photo')} ({h('new_photo')/len(seeds):.1f}/eye)")
        worst_row = max((r[s][v]["held"]["within_2.4"]["below_row"] / r[s][v]["held"]["within_2.4"]["channels"], s) for s in seeds)
        w = lambda k: sum(r[s][v]["held"]["whole_eye"][k] for s in seeds)
        print(f"   worst eye below row {100*worst_row[0]:.1f} % ({worst_row[1]}); whole eye channels {w('channels')} same parent {w('same_parent')} to the bit {w('flow_to_the_bit')} 1e-9 {w('flow_within_1e-9')} largest rel change {max(r[s][v]['held']['held_flow_largest_relative_change_whole_eye'] for s in seeds):.3g}")
    td = lambda k: st.mean(col(v, lambda e: e["thin_directions"][k]))
    rd = col(v, lambda e: e["thin_directions"]["more_than_60_deg_off_the_radius_0.8_to_1.5"])
    print(f" thin: radial {td('within_30_deg_of_the_radius_0.8_to_1.5'):.2f} round {st.mean(rd):.2f} eyes round > 0.5: {sum(x > 0.5 for x in rd)}")
    for k in ("mm_per_mm2_0.8_to_1.5", "mm_per_mm2_1.5_to_2", "tissue_farther_than_150um_0.8_to_1.5", "tissue_farther_than_150um_1.5_to_2"):
        vals = col(v, lambda e: e["density"][k]); u = col("U", lambda e: e["density"][k])
        extra = f" eyes >10% below U {sum(a < 0.9*b for a, b in zip(vals, u))}" if k.startswith("mm") else f" eyes > 3 %: {sum(x > 0.03 for x in vals)}"
        print(f" {k}: mean {st.mean(vals):.4f}{extra}")
    for k in ("supplying", "side_branches_per_mm", "rows_on_0.8", "rows_on_1.0", "rows_on_1.2", "rows_on_1.2_ge15", "straight_radial_on_1.2", "av_crossings_cut15", "kept_mm_per_mm2_cut15"):
        vals = col(v, lambda e: e["built_for"][k]); u = col("U", lambda e: e["built_for"][k])
        print(f" {k}: mean {st.mean(vals):.2f} min {min(vals):.2f} fewer than U in {sum(a < b for a, b in zip(vals, u))} more in {sum(a > b for a, b in zip(vals, u))}" + (f" within 14-18: {sum(14 <= x <= 18 for x in vals)}" if k == "supplying" else "") + (f" <10: {sum(x < 10 for x in vals)} >28: {sum(x > 28 for x in vals)}" if k.startswith("av_") else ""))
    inv = col(v, lambda e: e["invariants"])
    print(f" invariants hold {sum(i['holds'] for i in inv)}; crossings {sum(i['crossings_of_own_type'] for i in inv)}; wider {sum(i['rows_wider_than_parent'] for i in inv)}; shared mine/engine {sum(i['shared_edges_my_count'] for i in inv)}/{sum(i['shared_edges_left_engine'] for i in inv)}; max flow err {max(i['flow_is_the_hanging_demand_max_rel_error'] for i in inv):.2g}; site rows other flow {min(i['site_rows_with_other_flow_than_the_state'] for i in inv)}-{max(i['site_rows_with_other_flow_than_the_state'] for i in inv)}")
    if v != "U":
        last = col(v, lambda e: e["stage"].get("last_round_with_a_move")); print(f" last round with a move: median {st.median(last)} max {max(last)} eyes moving in round 40: {sum(x == 40 for x in last)}; taken back/eye {st.mean(col(v, lambda e: e['stage'].get('taken_back_all_rounds', 0))):.0f}")
        tm = lambda zone, k: [r[s][v]["table_moves"][zone][k] for s in seeds]
        print(f" rows beyond 4 mm moved >10 um in {sum(x > 0 for x in tm('beyond_4', 'moved_over_10um'))} eyes; largest move beyond 4 mm {max(tm('beyond_4', 'largest_move_um')):.1f} um; >0.1um in {sum(x > 0 for x in tm('beyond_4', 'moved_over_0p1um'))} eyes; farthest >1um {max(r[s][v]['table_moves']['farthest_site_row_that_moves_over_1um_mm'] or 0 for s in seeds):.2f} mm")

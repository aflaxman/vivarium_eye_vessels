"""Flow by the judge's solve (flow_solve.py, unchanged; case A, the specification's boundary conditions): the refined
prototype as judge B solved it (octa/round3/judging/anatomy_b/work/flow, his files) beside the same eyes with the nerve
fibre bed by rule 3.6 (work/flow, solved here).      python jm_flow_compare.py OUT.json"""
import json, sys
from pathlib import Path
import numpy as np
J = Path(__file__).resolve().parent.parent
BEFORE = J.parents[1] / "judging" / "anatomy_b" / "work" / "flow"
NOW = J / "work" / "flow"

def case_a(m):
    return [v for k, v in m["cases"].items() if k.startswith("A")][0]

def rows(m):
    a = case_a(m); c = a["capillaries"]; ring = c["ring 0.5 to 1.4 mm"]; near = c["within 0.75 mm of the fovea"]
    out = {}
    nf = ring.get("nerve fibre layer") or {}
    out["nerve fibre bed, ring: red-cell speed, mean by length (mm/s)"] = (nf.get("red_cell_speed_mm_s (by length)") or {}).get("mean")
    out["nerve fibre bed, ring: median by length (mm/s)"] = (nf.get("red_cell_speed_mm_s (by length)") or {}).get("median")
    out["nerve fibre bed, ring: SD over mean of the speed by length"] = nf.get("sd_over_mean_of_speed_by_length")
    out["nerve fibre bed, ring: SD over mean of the speed per vessel"] = nf.get("sd_over_mean_of_speed_per_vessel")
    out["nerve fibre bed, ring: share of length below a tenth of its mean speed"] = nf.get("share_of_length_below_a_tenth_of_the_mean_speed")
    out["nerve fibre bed, ring: share of length with red cells below 0.1 mm/s"] = nf.get("share_of_length_with_red_cells_below_0.1_mm_s")
    out["nerve fibre bed, ring: vessels between junctions"] = nf.get("vessels")
    out["nerve fibre bed, ring: flow per vessel, mean (pL/s)"] = (nf.get("flow_pl_s (per vessel)") or {}).get("mean")
    three = near["three beds of the inner retina"]
    out["F3 three beds within 0.75 mm: red-cell speed, mean per vessel (mm/s)"] = three["red_cell_speed_mm_s (per vessel)"]["mean"]
    out["F3 flow per capillary within 0.75 mm (pL/s)"] = three["flow_pl_s (per vessel)"]["mean"]
    for bed in ("superficial", "intermediate", "deep"):
        out[f"F4 SD over mean of the speed per vessel, ring, {bed}"] = ring[bed]["sd_over_mean_of_speed_per_vessel"]
        out[f"F5 share of length below a tenth of the mean speed, ring, {bed}"] = ring[bed]["share_of_length_below_a_tenth_of_the_mean_speed"]
        out[f"red-cell speed, mean by length, ring, {bed} (mm/s)"] = ring[bed]["red_cell_speed_mm_s (by length)"]["mean"]
    out["F6 speed in the deep bed over that in the two beds above, ring"] = ring["speed_in_the_deep_bed_over_that_in_the_two_beds_above (means by length)"]
    ar = a["arterial_roots"]
    out["F7 pressure the solve needs at the arterial roots, weighted by inflow (mmHg)"] = ar["solved_pressure_mmhg (weighted by inflow)"]["mean"]
    hp = ar["highest_solved_pressure_mmhg"]; out["F7 highest single root (mmHg)"] = hp if not isinstance(hp, dict) else hp.get("value", None)
    tp = ar["tree_pressure_there_mmhg (weighted by inflow)"]; out["pressure of the tree there (mmHg)"] = tp["mean"] if isinstance(tp, dict) else tp
    out["share of roots whose tree pressure lies below the solved one"] = ar["share_of_roots_whose_tree_pressure_lies_below_the_solved_one"]
    out["F8 share of the venous roots that give blood to the beds"] = a["venous_roots"]["share_that_give_blood_to_the_bed"]
    out["not solved: share of the length not drawn in the field proper"] = a["not_solved"]["share_of_the_length_not_drawn_in_the_field_proper"]
    out["arterial roots / venous roots (number)"] = None
    out["arterial roots"] = m["roots"]["arterial"]; out["venous roots"] = m["roots"]["venous"]
    return out

result = {}
eyes = [s for s in range(6001, 6009) if (BEFORE / f"combined_{s}_fovea3.json").exists() and (NOW / f"nfl_{s}_fovea3.json").exists()]
b = {s: rows(json.loads((BEFORE / f"combined_{s}_fovea3.json").read_text())) for s in eyes}
n = {s: rows(json.loads((NOW / f"nfl_{s}_fovea3.json").read_text())) for s in eyes}
result["eyes"] = eyes
for key in b[eyes[0]]:
    have = [s for s in eyes if b[s][key] is not None and n[s][key] is not None]
    if len(have) < 2:
        continue
    vb = [b[s][key] for s in have]; vn = [n[s][key] for s in have]
    result[key] = {"before": {"mean": float(np.mean(vb)), "sd": float(np.std(vb, ddof=1)), "by_eye": [round(float(v), 4) for v in vb]}, "now": {"mean": float(np.mean(vn)), "sd": float(np.std(vn, ddof=1)), "by_eye": [round(float(v), 4) for v in vn]}, "eyes": have}
    print(f"{key} | {np.mean(vb):.4g} +- {np.std(vb, ddof=1):.3g} | {np.mean(vn):.4g} +- {np.std(vn, ddof=1):.3g} | n {len(have)} | 6001: {vb[0]:.4g} -> {vn[0]:.4g}" + (f"; 6005: {vb[have.index(6005)]:.4g} -> {vn[have.index(6005)]:.4g}" if 6005 in have else ""))
Path(sys.argv[1]).write_text(json.dumps(result, indent=1) + "\n")

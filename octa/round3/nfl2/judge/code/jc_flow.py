"""Flow by the specification's solve (judge B's flow_solve.py, unchanged; case A) in three columns for the eyes solved here:
round 1's bed (judge B's own files), the first rebuild (the first judge's files), the mended bed (solved here). The rows are
the first judge's (the functions case_a and rows of his jm_flow_compare.py, copied as they are).
    python jc_flow.py OUT.json EYE..."""
import json, sys
from pathlib import Path
J = Path(__file__).resolve().parent.parent
R3 = J.parents[1]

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


out = {}
for e in sys.argv[2:]:
    files = {"round 1's bed": R3 / "judging" / "anatomy_b" / "work" / "flow" / f"combined_{e}_fovea3.json", "first rebuild": R3 / "nfl" / "judge" / "work" / "flow" / f"nfl_{e}_fovea3.json", "mended": J / "work" / "flow" / f"nfl2_{e}_fovea3.json"}
    cols = {k: rows(json.loads(p.read_text())) for k, p in files.items() if p.exists()}
    out[e] = cols
    print("## eye", e, list(cols))
    for name in next(iter(cols.values())):
        f = lambda v: "-" if v is None else (f"{v:.4g}" if isinstance(v, (int, float)) else str(v))
        print(name, "|", " | ".join(f(cols[c].get(name)) for c in cols))
Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n")

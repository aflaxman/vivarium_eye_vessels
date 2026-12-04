"""Chosen rows of several harness results side by side (my own reading aid; what is reported is the harness's table).

    ../py.sh work/rows.py NAME NAME ...     (work/out/NAME.json: quick; work/out/NAME_flow.json: network and flow)
"""
import json, sys
from pathlib import Path

out = Path(__file__).resolve().parent / "out"
if "--dir" in sys.argv:
    out = Path(sys.argv[sys.argv.index("--dir") + 1]).resolve()
    del sys.argv[sys.argv.index("--dir"):sys.argv.index("--dir") + 2]
names = [a for a in sys.argv[1:] if not a.startswith("--")]
device = "triton_3mm" if "--triton" in sys.argv else "angiovue_3mm"
form = "VLB" if "--vlb" in sys.argv else "VL"

def get(d, path):
    for k in path.split("/"):
        if not isinstance(d, dict) or k not in d:
            return None
        d = d[k]
    return d

def fmt(v):
    if v is None:
        return "-"
    if isinstance(v, float):
        return f"{v:.3g}" if abs(v) < 100 else f"{v:.0f}"
    return str(v)

REAL = {"closed15": "0.089", "links14": "0.312", "largest15": "0.110", "align": "0.187", "line0.5W": "7.6", "cut15": "0.326", "beading": "0.197", "floor": "0.141",
        "standout": "5.3/10.1/12.4/13.7", "spokes": "0.8/1.7/2.7/4.0", "widths1.2": ".8/3.2/5.0/3.6/1.1", "T0.50": "9.5/15.2/18.2/20.0", "T0.60": "5.6/10.4/12.7/14.9", "straight": "0.5/0.7/1.6/2.1",
        "kept mm/mm2": "4.4", "crossings": "17.2+-8.4", "F3 mean": "1.0-1.6", "F7 need": "<= tree", "F4 svp/icp/dcp": "<=.9/.9/.95", "pathways a/v": "9-11.6/10-11", "caps slab": "(39.6 start)"}
table = {}
for n in names:
    col = {}
    q = json.loads((out / f"{n}.json").read_text()) if (out / f"{n}.json").exists() else {}
    f = json.loads((out / f"{n}_flow.json").read_text()) if (out / f"{n}_flow.json").exists() else {}
    acq = get(q, f"pictures/devices/{device}/{form}") or []
    if acq:
        def mean_rows(key):
            vals = [a["rows"].get(key) for a in acq if a["rows"].get(key) is not None]
            return sum(vals) / len(vals) if vals else None
        def circ(group, key):
            return "/".join(fmt(sum(a[group][key][c] for a in acq) / len(acq)) for c in ("0.60", "0.80", "1.00", "1.20"))
        col["closed15"] = mean_rows("closed share at the cut that leaves 15 mm/mm2 of line")
        col["links14"] = mean_rows("share of the line in links at 14 mm/mm2")
        col["largest15"] = mean_rows("largest piece, share of the line, at 15 mm/mm2")
        col["align"] = mean_rows("alignment between strands (300 um blocks, 0.3 W)")
        col["line0.5W"] = mean_rows("length of line at 0.5 W (mm/mm2)")
        col["cut15"] = mean_rows("the cut that leaves 15 mm/mm2 of line (W)")
        col["beading"] = mean_rows("beading: SD over the mean brightness along a line")
        col["floor"] = mean_rows("floor level (W)")
        col["standout"] = circ("spokes", "stand_out")
        col["spokes"] = circ("spokes", "spokes")
        w = acq[0]["spokes"].get("width_classes_1.20") or acq[0]["spokes"].get("classes") or None
        for k in acq[0]["spokes"]:
            if "class" in k or "by_width" in k:
                w = acq[0]["spokes"][k]
        col["widths1.2"] = "/".join(fmt(float(v)) for v in (w.values() if isinstance(w, dict) else (w or [])))
        col["T0.50"] = circ("mycount", "T 0.50")
        col["T0.60"] = circ("mycount", "T 0.60")
        col["straight"] = circ("mycount", "spokes")
    src = f if f.get("network") else q
    nw = src.get("network", {})
    if nw:
        s = nw["slab"]
        col["drawn <12/12-15/15-20/20-25/25+"] = "/".join(f"{s['drawn_by_lumen_mm_per_mm2'][k]:.2f}" for k in ("under 12", "12 to 15", "15 to 20", "20 to 25", "25 and more"))
        col["caps slab"] = s["capillaries_mm_per_mm2"]
        col["nfl slab"] = s["nerve_fibre_bed_mm_per_mm2"]
        col["other a/v"] = s["other_arterioles_and_venules_mm_per_mm2"]
        for c in ("all", "of 15 um and more", "of 20 um and more"):
            col[f"circles {c}"] = "/".join(str(nw["circles"][r][c]) for r in ("0.60", "0.80", "1.00", "1.20"))
        col["kept mm/mm2"] = nw["labels"]["kept_length_mm_per_mm2"]
        col["crossings"] = nw["labels"]["crossings_among_kept"]
        col["bifurc kept/parent"] = f"{nw['labels']['bifurcations_all_branches_kept']}/{nw['labels']['bifurcations_parent_kept']}"
        col["pathways a/v"] = f"{nw['labels']['pathways_per_mm2_arterial']:.1f}/{nw['labels']['pathways_per_mm2_venous']:.1f}"
        col["supplying all;art"] = f"{nw['branching']['both']['vessels_of_20um_and_more_into_the_field']};{nw['branching']['arterial']['vessels_of_20um_and_more_into_the_field']}"
        col["side/mm drawn;any"] = f"{nw['branching']['arterial']['drawn_side_branches_per_mm']:.1f};{nw['branching']['arterial']['all_that_leaves_per_mm']:.1f}"
        col["gen/1.2mm drawn;any"] = f"{nw['branching']['arterial']['generations_per_1.2mm_drawn_forks']:.1f};{nw['branching']['arterial']['generations_per_1.2mm_any_fork']:.1f}"
        col["orders dropped;entry"] = f"{nw['branching']['arterial']['orders_dropped_drawn_mean']:.1f};{nw['branching']['arterial']['order_at_entry_all_of_the_kind_mean']:.1f}"
        col["in no tree a/v"] = f"{nw['branching']['arterial_pieces_in_no_tree']}/{nw['branching']['venous_pieces_in_no_tree']}"
        pl = nw["places"]
        col["places art /mm2; <15; <20"] = f"{pl['arterial']['per_mm2']:.1f}; {pl['arterial']['share_on_drawn_vessels_under_15um']:.2f}; {pl['arterial']['share_on_drawn_vessels_under_20um']:.2f}"
        col["places ven /mm2; <15; <20"] = f"{pl['venous']['per_mm2']:.1f}; {pl['venous']['share_on_drawn_vessels_under_15um']:.2f}; {pl['venous']['share_on_drawn_vessels_under_20um']:.2f}"
        wy = nw.get("ways", {})
        for k, v in wy.items():
            if isinstance(v, dict) and "median" in str(v):
                pass
    fl = f.get("flow", {}).get("rows", {})
    if fl:
        col["F3 mean"] = fl["F3 speed of red cells there (mm/s): mean"]
        col["F3 median"] = fl["F3 speed of red cells there (mm/s): median"]
        col["ring speed mean"] = fl["speed of red cells in the ring, three beds (mm/s): mean"]
        col["F4 svp/icp/dcp"] = "/".join(f"{fl[f'F4 SD over mean of capillary speed per vessel, {b} bed']:.2f}" for b in ("superficial", "intermediate", "deep"))
        col["F5 svp/icp/dcp"] = "/".join(f"{fl[f'F5 share of the capillary length below a tenth of the mean speed, {b} bed']:.2f}" for b in ("superficial", "intermediate", "deep"))
        col["F6"] = fl["F6 speed in the deep bed over that in the two beds above"]
        col["F7 need"] = fl["F7 pressure the solve needs at the arterial roots (mmHg, weighted by inflow): mean"]
        col["F7 highest"] = fl["F7 the same: highest"]
        col["F7 tree has"] = fl["F7 pressure the arterial tree has there (mmHg, weighted by inflow): mean"]
        col["F7 a->v solved"] = fl["F7 pressure from an arterial root to the nearest venous root, as solved (mmHg, weighted by inflow): mean"]
        col["F7 a->v trees leave"] = fl["F7 what the trees leave there (mmHg, weighted by inflow): mean"]
        col["F8"] = fl["F8 share of venous roots that give blood to the beds"]
        col["roots a/v per mm2"] = f"{fl['arterial roots per mm2 of what is saved']:.1f}/{fl['venous roots per mm2 of what is saved']:.1f}"
        col["not solved"] = fl["share of the length that is not drawn without a pressure (field proper)"]
        wy = f["flow"].get("ways", {})
        col["way median;p95 mm"] = f"{wy.get('median_mm', float('nan')):.2f};{wy.get('p95_mm', float('nan')):.2f}"
    table[n] = col
keys = []
for col in table.values():
    for k in col:
        if k not in keys:
            keys.append(k)
width = max(len(k) for k in keys) + 1
cw = max(18, max(len(n) for n in names) + 1)
print(" " * width + "real".ljust(cw) + "".join(n.ljust(cw) for n in names))
for k in keys:
    print(k.ljust(width) + REAL.get(k, "").ljust(cw) + "".join(fmt(table[n].get(k)).ljust(cw) for n in names))

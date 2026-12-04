"""Rows of harness results side by side (plain Python; reads out/NAME.json)."""
import json, sys
from pathlib import Path
J = Path(__file__).resolve().parents[1]
names = sys.argv[1:]
res = {}
for n in names:
    p = J / "out" / f"{n}.json"
    if p.exists():
        res[n] = json.loads(p.read_text())
names = [n for n in names if n in res]
def mean(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None
def fmt(x, d=3):
    return "-" if x is None else (f"{x:.{d}f}" if isinstance(x, float) else str(x))
for device in ("angiovue_3mm", "triton_3mm"):
    for form in ("VL", "VLB"):
        have = [n for n in names if "pictures" in res[n] and device in res[n]["pictures"]["devices"] and form in res[n]["pictures"]["devices"][device]]
        if not have:
            continue
        print(f"\n== {device} {form}: " + " | ".join(have))
        shots = {n: res[n]["pictures"]["devices"][device][form] for n in have}
        for row in shots[have[0]][0]["rows"]:
            print(f"{row[:58]:58s} " + " | ".join(fmt(mean([s["rows"][row] for s in shots[n]])) + " (" + ", ".join(fmt(s["rows"][row]) for s in shots[n]) + ")" for n in have))
        for label, getter in (("stand out", lambda s, c: s["spokes"]["stand_out"][c]), ("spokes", lambda s, c: s["spokes"]["spokes"][c]), ("crossings", lambda s, c: s["spokes"]["crossings"][c]), ("straight radial (mycount)", lambda s, c: s["mycount"]["spokes"][c]),
                              ("bright T0.50", lambda s, c: s["mycount"]["T 0.50"][c]), ("bright T0.60", lambda s, c: s["mycount"]["T 0.60"][c])):
            print(f"{label:58s} " + " | ".join(" / ".join(fmt(mean([getter(s, c) for s in shots[n]]), 1) for c in ("0.60", "0.80", "1.00", "1.20")) for n in have))
        print(f"{'width classes 1.2 mm (stand out)':58s} " + " | ".join(" / ".join(fmt(mean([s["spokes"]["width_classes_1.2mm"][k] for s in shots[n] if s["spokes"]["width_classes_1.2mm"]]), 1) for k in ("under 22", "22 to 26", "26 to 30", "30 to 36", "36 and more")) for n in have))
have = [n for n in names if "network" in res[n]]
if have:
    print("\n== network: " + " | ".join(have))
    for label, f in (
        ("drawn by lumen <12/12-15/15-20/20-25/25+", lambda r: " / ".join(fmt(v, 2) for v in r["slab"]["drawn_by_lumen_mm_per_mm2"].values())),
        ("drawn; capillaries 3 beds; NFL; other art/ven", lambda r: f'{r["slab"]["drawn_mm_per_mm2"]:.2f}; {r["slab"]["capillaries_mm_per_mm2"]:.1f}; {r["slab"]["nerve_fibre_bed_mm_per_mm2"]:.1f}; {r["slab"]["other_arterioles_and_venules_mm_per_mm2"]:.2f}'),
        ("across 0.6/0.8/1.0/1.2: all", lambda r: " / ".join(str(r["circles"][c]["all"]) for c in ("0.60", "0.80", "1.00", "1.20"))),
        ("  of 15+", lambda r: " / ".join(str(r["circles"][c]["of 15 um and more"]) for c in ("0.60", "0.80", "1.00", "1.20"))),
        ("  of 20+", lambda r: " / ".join(str(r["circles"][c]["of 20 um and more"]) for c in ("0.60", "0.80", "1.00", "1.20"))),
        ("  of 25+", lambda r: " / ".join(str(r["circles"][c]["of 25 um and more"]) for c in ("0.60", "0.80", "1.00", "1.20"))),
        ("supplying >=20 um: all; arterial", lambda r: f'{r["branching"]["both"]["vessels_of_20um_and_more_into_the_field"]}; {r["branching"]["arterial"]["vessels_of_20um_and_more_into_the_field"]}'),
        ("art: side br/mm drawn / any; gen/1.2 drawn / any", lambda r: " / ".join(fmt(r["branching"]["arterial"].get(k), 1) for k in ("drawn_side_branches_per_mm", "all_that_leaves_per_mm", "generations_per_1.2mm_drawn_forks", "generations_per_1.2mm_any_fork"))),
        ("art: orders dropped drawn; entry drawn; entry all", lambda r: " / ".join(fmt(r["branching"]["arterial"].get(k), 1) for k in ("orders_dropped_drawn_mean", "order_at_entry_drawn_mean", "order_at_entry_all_of_the_kind_mean"))),
        ("pieces in no tree art / ven", lambda r: f'{r["branching"].get("arterial_pieces_in_no_tree")} / {r["branching"].get("venous_pieces_in_no_tree")}'),
        ("labels: kept length; crossings; bif all/parent", lambda r: f'{r["labels"]["kept_length_mm_per_mm2"]:.2f}; {r["labels"]["crossings_among_kept"]}; {r["labels"]["bifurcations_all_branches_kept"]} / {r["labels"]["bifurcations_parent_kept"]}'),
        ("  at 20 um: length; crossings", lambda r: f'{r["labels"]["kept_length_at_20um_mm_per_mm2"]:.2f}; {r["labels"]["crossings_among_kept_at_20um"]}'),
        ("  kept across 1.2: art, ven; pathways/mm2 art, ven", lambda r: f'{r["labels"]["kept_across_1.2mm_arteries"]}, {r["labels"]["kept_across_1.2mm_veins"]}; {r["labels"]["pathways_per_mm2_arterial"]:.1f}, {r["labels"]["pathways_per_mm2_venous"]:.1f}'),
        ("  crossings all drawn; lumens overlap", lambda r: f'{r["labels"]["crossings_among_all_drawn"]}; {r["labels"]["crossings_with_lumens_that_overlap"]}'),
        ("places art: /mm2; <15; <20", lambda r: " ; ".join(fmt(r["places"]["arterial"][k], 2) for k in ("per_mm2", "share_on_drawn_vessels_under_15um", "share_on_drawn_vessels_under_20um"))),
        ("places ven: /mm2; <15; <20", lambda r: " ; ".join(fmt(r["places"]["venous"][k], 2) for k in ("per_mm2", "share_on_drawn_vessels_under_15um", "share_on_drawn_vessels_under_20um"))),
    ):
        print(f"{label:58s} " + " | ".join(f(res[n]["network"]) for n in have))
    for way in res[have[0]]["network"]["ways"]:
        for bed in ("superficial bed", "three beds"):
            print(f"{('way ' + way[:30] + ', ' + bed)[:58]:58s} " + " | ".join(" / ".join(fmt(res[n]["network"]["ways"][way][bed].get(k), 2) for k in ("median_mm", "p95_mm", "longest_mm")) for n in have))
have = [n for n in names if "flow" in res[n]]
if have:
    print("\n== flow: " + " | ".join(have))
    for row in res[have[0]]["flow"]["rows"]:
        print(f"{row[:70]:70s} " + " | ".join(fmt(res[n]["flow"]["rows"].get(row)) for n in have))
    w = res[have[0]]["flow"]["ways"]
    for k in w:
        if isinstance(w[k], (int, float)):
            print(f"{('way of the blood: ' + k)[:70]:70s} " + " | ".join(fmt(res[n]["flow"]["ways"].get(k)) for n in have))

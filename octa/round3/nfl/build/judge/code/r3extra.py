"""Round 3, judge A: numbers eye by eye, and rows that the round 2 table does not have, from the measurement
files of measure_net.py (work/m/DESIGN/NAME.json; the round 2 judge's code, unchanged) and r3third.py.

    python r3extra.py        -> work/extra3.json, and the numbers on the screen
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

J = Path(__file__).resolve().parent.parent
M = J / "work" / "m"
EIGHT = [f"{s}_fovea3" for s in range(6001, 6009)]
M4 = [f"{s}_m4" for s in range(6001, 6009)]
UNSEEN = [f"{s}_fovea3" for s in (6101, 6102, 6103, 6104)]
BEDS3 = ("superficial", "intermediate", "deep")
DESIGNS = ("combined", "sprouts", "lobules", "fitted", "units")


def load(design: str, name: str) -> dict | None:
    path = M / design / f"{name}.json"
    return json.loads(path.read_text()) if path.exists() else None


def g(d, *keys):
    for k in keys:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d


def ms(values) -> dict:
    v = [float(x) for x in values if x is not None]
    if not v:
        return {"n": 0}
    return {"n": len(v), "mean": float(np.mean(v)), "sd": float(np.std(v, ddof=1)) if len(v) > 1 else 0.0, "least": float(min(v)), "most": float(max(v)), "by_eye": [round(x, 4) for x in v]}


def crossings(m: dict) -> dict:
    """Crossings without a junction at one depth per 3 mm field, by what crosses what (nerve fibre bed apart)."""
    pairs = g(m, "wiring", "crossings_without_a_junction", "pairs") or {}
    out = {"same bed (superficial, intermediate, deep)": 0, "a bed against another bed (1 to 3)": 0, "a bed (1 to 3) against a vessel between beds": 0, "vessels between beds among themselves": 0,
           "a bed (1 to 3) or a vessel between beds against a drawn vessel": 0, "nerve fibre bed against anything": 0, "en face, two capillaries of the intermediate bed (per mm2)": 0.0}
    names = {"superficial bed": 1, "intermediate bed": 2, "deep bed": 3, "vessel between beds": 4, "nerve fibre bed": 0, "drawn artery": 5, "drawn vein": 6}
    for key, v in pairs.items():
        a, b = (names[x] for x in key.split(" x "))
        n = v["at_one_depth"]
        if 0 in (a, b):
            out["nerve fibre bed against anything"] += n
        elif a == b and a in (1, 2, 3):
            out["same bed (superficial, intermediate, deep)"] += n
        elif a in (1, 2, 3) and b in (1, 2, 3):
            out["a bed against another bed (1 to 3)"] += n
        elif a in (1, 2, 3) and b == 4:
            out["a bed (1 to 3) against a vessel between beds"] += n
        elif a == 4 and b == 4:
            out["vessels between beds among themselves"] += n
        elif b in (5, 6) and a in (1, 2, 3, 4):
            out["a bed (1 to 3) or a vessel between beds against a drawn vessel"] += n
        if key == "intermediate bed x intermediate bed":
            out["en face, two capillaries of the intermediate bed (per mm2)"] = v["cross_en_face_per_mm2"]
    for bed in BEDS3:
        out[f"same bed: {bed}"] = int((pairs.get(f"{bed} bed x {bed} bed") or {}).get("at_one_depth", 0))
    return out


def main() -> None:
    out: dict = {}
    for design in DESIGNS:
        eight = [load(design, n) for n in EIGHT]
        m4 = [load(design, n) for n in M4]
        unseen = [load(design, n) for n in UNSEEN]
        if not any(eight):
            continue
        d: dict = {"eyes_measured": sum(x is not None for x in eight), "m4_measured": sum(x is not None for x in m4), "unseen_measured": sum(x is not None for x in unseen)}
        key = "share_of_a_bed_in_its_largest_connected_part (the bed's own vessels, field proper)"
        d["largest_part"] = {b: ms(g(m, "wiring", "ends_and_islands", key, b) for m in eight) for b in BEDS3}
        d["largest_part_unseen"] = {b: ms(g(m, "wiring", "ends_and_islands", key, b) for m in unseen) for b in BEDS3}
        d["on_no_way"] = ms(g(m, "wiring", "both_sides", "on_no_way_from_an_artery_to_a_vein") for m in eight)
        d["on_no_way_unseen"] = ms(g(m, "wiring", "both_sides", "on_no_way_from_an_artery_to_a_vein") for m in unseen)
        d["blind_ends"] = ms(g(m, "wiring", "ends_and_islands", "blind_ends_of_vessels_not_drawn_in_the_field_proper") for m in eight + unseen)
        d["tips_with_nothing"] = ms(g(m, "wiring", "ends_and_islands", "tips_of_drawn_vessels_with_nothing_at_the_tip_in_the_field_proper") for m in eight + unseen)
        d["islands_certain"] = ms(g(m, "wiring", "ends_and_islands", "islands (parts without a drawn vessel)", "certain (no cut end)") for m in eight + unseen)
        parts = "parts_of_the_graph_of_vessels_not_drawn"
        d["parts_one_side_certain"] = ms((g(m, "wiring", "both_sides", parts, "arteries only, certain", "parts") or 0) + (g(m, "wiring", "both_sides", parts, "veins only, certain", "parts") or 0) + (g(m, "wiring", "both_sides", parts, "neither, certain", "parts") or 0) if m and "wiring" in m else None for m in eight + unseen)
        cr = [crossings(m) for m in eight if m and "wiring" in m]
        d["crossings_at_one_depth_per_field"] = {k: ms(c[k] for c in cr) for k in (cr[0] if cr else {})}
        cru = [crossings(m) for m in unseen if m and "wiring" in m]
        d["crossings_at_one_depth_per_field_unseen"] = {k: ms(c[k] for c in cru) for k in (cru[0] if cru else {}) if k.startswith("same bed (")}
        d["nasal_length_by_calibre"] = {b: ms(g(m, "nasal", "1mm", "beds", b, "capillaries_by_calibre_mm_per_mm2") for m in m4) for b in BEDS3 + ("nerve fibre layer",)}
        d["nasal_loop_wall_to_wall_um2"] = {
            "superficial with the drawn vessels": ms(g(m, "nasal", "loops_1mm", "superficial", "with_drawn_vessels_wall_to_wall", "mean_um2") for m in m4),
            "superficial own": ms(g(m, "nasal", "loops_1mm", "superficial", "wall_to_wall", "mean_um2") for m in m4),
            "intermediate": ms(g(m, "nasal", "loops_1mm", "intermediate", "wall_to_wall", "mean_um2") for m in m4),
            "deep": ms(g(m, "nasal", "loops_1mm", "deep", "wall_to_wall", "mean_um2") for m in m4),
        }
        d["nasal_closed_share (between centrelines)"] = {
            "superficial with the drawn vessels": ms(g(m, "nasal", "loops_1mm", "superficial", "with_drawn_vessels_between_centrelines", "share_of_window_in_closed_loops") for m in m4),
            "superficial own": ms(g(m, "nasal", "loops_1mm", "superficial", "between_centrelines", "share_of_window_in_closed_loops") for m in m4),
            "intermediate": ms(g(m, "nasal", "loops_1mm", "intermediate", "between_centrelines", "share_of_window_in_closed_loops") for m in m4),
            "deep": ms(g(m, "nasal", "loops_1mm", "deep", "between_centrelines", "share_of_window_in_closed_loops") for m in m4),
        }
        ib = "intermediate_bed_against_the_deep_bed"
        d["inclination_deg"] = {b: ms(g(m, "deep", ib, b, "inclination_to_the_plane_deg_mean (length-weighted)") for m in eight) for b in BEDS3}
        d["ring_length_by_calibre"] = {b: ms(g(m, "basic", "parafoveal_ring_0.5_to_1.4mm", "beds", b, "capillaries_by_calibre_mm_per_mm2") for m in eight) for b in BEDS3 + ("nerve fibre layer",)}
        d["zone_over_declared"] = ms(g(m, "zone", "declared_outline", "measured_over_declared_area") for m in eight)
        d["zone_over_declared_unseen"] = ms(g(m, "zone", "declared_outline", "measured_over_declared_area") for m in unseen)
        d["deepest_vessel_inside_um"] = ms(g(m, "zone", "declared_outline", "deepest_vessel_inside_um") for m in eight + unseen)
        ring = "ring_of_the_superficial_slab (beds 0, 1 and drawn vessels)"
        d["ring_closed"] = [g(m, "zone", ring, "closed_by_junctions (the largest connected part alone encloses the centre)") for m in eight + unseen]
        out[design] = d
    (J / "work" / "extra3.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    f = lambda x: "n/a" if not x or not x.get("n") else f"{x['mean']:.3g} +- {x['sd']:.2g} ({x['least']:.3g} to {x['most']:.3g})"  # noqa: E731
    for design, d in out.items():
        print(f"== {design}: eyes {d['eyes_measured']}, m4 {d['m4_measured']}, unseen {d['unseen_measured']}")
        print("  largest part:", {b: f(v) for b, v in d["largest_part"].items()}, "| by eye superficial:", d["largest_part"]["superficial"].get("by_eye"))
        print("  largest part, unseen:", {b: f(v) for b, v in d["largest_part_unseen"].items()}, "| by eye superficial:", d["largest_part_unseen"]["superficial"].get("by_eye"))
        print("  on no way:", f(d["on_no_way"]), "unseen", d["on_no_way_unseen"].get("by_eye"), "| blind ends", d["blind_ends"].get("by_eye"), "| tips with nothing", d["tips_with_nothing"].get("by_eye"), "| islands", d["islands_certain"].get("by_eye"), "| one-sided parts", d["parts_one_side_certain"].get("by_eye"))
        for k, v in d["crossings_at_one_depth_per_field"].items():
            print("  crossings at one depth:", k, f(v), v.get("by_eye") if k.startswith("same bed (") else "")
        print("  crossings same bed, unseen:", {k: v.get("by_eye") for k, v in d["crossings_at_one_depth_per_field_unseen"].items()})
        print("  nasal length:", {b: f(v) for b, v in d["nasal_length_by_calibre"].items()}, "| intermediate by eye:", d["nasal_length_by_calibre"]["intermediate"].get("by_eye"))
        print("  nasal loops wall to wall:", {b: f(v) for b, v in d["nasal_loop_wall_to_wall_um2"].items()})
        print("  nasal closed share:", {b: f(v) for b, v in d["nasal_closed_share (between centrelines)"].items()})
        print("  inclination:", {b: f(v) for b, v in d["inclination_deg"].items()})
        print("  zone over declared:", f(d["zone_over_declared"]), "unseen", d["zone_over_declared_unseen"].get("by_eye"), "| deepest inside um", f(d["deepest_vessel_inside_um"]), "| ring closed", d["ring_closed"])


if __name__ == "__main__":
    main()

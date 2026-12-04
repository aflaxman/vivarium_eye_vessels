"""Round 3, judge A: the third dimension of each bed over the eyes (from r3third.py) -> work/third3.json."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

J = Path(__file__).resolve().parent.parent
T = J / "work" / "third"
BEDS3 = ("superficial", "intermediate", "deep")
FAR = "1.5 mm and more from the foveal centre (the slope no longer acts)"
RING = "parafoveal ring 0.5 to 1.4 mm"
NASAL = "window of 1 x 1 mm at (2, 0)"


def load(design: str, name: str):
    path = T / f"{design}_{name}.json"
    return json.loads(path.read_text()) if path.exists() else None


def ms(values, digits=3):
    v = [float(x) for x in values if x is not None]
    if not v:
        return None
    return {"n": len(v), "mean": round(float(np.mean(v)), digits), "sd": round(float(np.std(v, ddof=1)), digits) if len(v) > 1 else 0.0, "least": round(min(v), digits), "most": round(max(v), digits)}


def g(d, *keys):
    for k in keys:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d


def main() -> None:
    out: dict = {}
    for design in ("combined", "sprouts", "lobules", "fitted"):
        eight = [load(design, f"{s}_fovea3") for s in range(6001, 6009)]
        m4 = [load(design, f"{s}_m4") for s in range(6001, 6009)]
        eight = [x for x in eight if x]
        m4 = [x for x in m4 if x]
        if not eight:
            continue
        d: dict = {"fields_3mm": len(eight), "fields_4mm": len(m4)}
        cf = "crossings_in_the_field_proper"
        for b in BEDS3:
            c = {
                "cross_en_face_per_mm2": ms(g(x, cf, b, "cross_en_face_per_mm2") for x in eight),
                "lumens_overlap_in_depth_per_field (round 2's count)": ms(g(x, cf, b, "at_one_depth (round 2's count: gap below 0)") for x in eight),
                "lumens_overlap_in_space_per_field": ms(g(x, cf, b, "by_gap_in_space (least distance of the two pieces less the radii)", "lumens overlap (gap below 0)", "count") for x in eight),
                "walls_0_to_2um_apart_in_space_per_field": ms(g(x, cf, b, "by_gap_in_space (least distance of the two pieces less the radii)", "walls 0 to 2 um apart", "count") for x in eight),
                "gap_in_depth_um_5_percent_point": ms(g(x, cf, b, "gap_between_the_walls_in_depth_um", "5 %") for x in eight),
                "gap_in_depth_um_median": ms(g(x, cf, b, "gap_between_the_walls_in_depth_um", "median") for x in eight),
                "distance_of_centres_in_depth_um_median": ms(g(x, cf, b, "distance_of_the_centres_in_depth_um", "median") for x in eight),
            }
            d.setdefault("crossings_of_one_bed", {})[b] = c
        cb = "crossings_of_vessels_with_different_labels"
        pairs = ("superficial x intermediate", "superficial x deep", "intermediate x deep", "superficial x vessel between beds", "intermediate x vessel between beds", "deep x vessel between beds")
        d["crossings_of_two_labels"] = {p: {"lumens_overlap_in_depth_per_field": ms((g(x, cb, p, "lumens_overlap_in_depth (round 2's rule)") or 0) for x in eight), "lumens_overlap_in_space_per_field": ms((g(x, cb, p, "lumens_overlap_in_space") or 0) for x in eight),
                                            "in_depth_by_ring (0-0.5, 0.5-0.75, 0.75-1, 1-1.5, beyond; sum of the fields)": np.sum([g(x, cb, p, "of_those_in_depth_by_ring") or [0] * 5 for x in eight], axis=0).tolist()} for p in pairs}
        th = "inside_the_thickness_of_the_layer_model"
        for region, nets in ((FAR, eight), (RING, eight), (NASAL, m4)):
            if not nets:
                continue
            r: dict = {}
            for b in BEDS3:
                r[b] = {
                    "thickness_allowed_um": ms((g(x, th, region, b, "thickness_allowed_um_mean") for x in nets), 1),
                    "share_of_length_with_the_centre_outside": ms(g(x, th, region, b, "share_of_length_with_the_centre_outside") for x in nets),
                    "share_of_length_with_the_lumen_reaching_outside": ms(g(x, th, region, b, "share_of_length_with_the_lumen_reaching_outside") for x in nets),
                    "farthest_a_lumen_reaches_outside_um (above; below)": [ms(((g(x, th, region, b, "farthest_a_lumen_reaches_outside_um (above, below)") or [None, None])[i] for x in nets), 1) for i in (0, 1)],
                    "depth_quantiles_um (1, 5, 25, 50, 75, 95, 99 % of length; mean of the eyes)": np.round(np.mean([g(x, th, region, b, "depth_relative_to (z_ipl_inl for the intermediate, z_inl_opl for the deep, z_nfl_gcl for the superficial bed) um: 1, 5, 25, 50, 75, 95, 99 % of length") for x in nets if g(x, th, region, b)], axis=0), 1).tolist() if any(g(x, th, region, b) for x in nets) else None,
                }
            r["intermediate"]["share_above_z_ipl_inl_less_9um (Optovue: superficial slab)"] = ms(g(x, th, region, "intermediate", "share_of_length_above_z_ipl_inl_less_9um (Optovue: in the superficial slab)") for x in nets)
            r["intermediate"]["share_below_z_ipl_inl_plus_15.6um (Topcon: deep slab)"] = ms(g(x, th, region, "intermediate", "share_of_length_below_z_ipl_inl_plus_15.6um (Topcon: in the deep slab)") for x in nets)
            d.setdefault("inside_the_thickness", {})[region] = r
        fl = "how_the_bed_fills_its_thickness"
        for region, nets in ((RING, eight), (NASAL, m4)):
            if not nets:
                continue
            d.setdefault("fill", {})[region] = {b: {
                "inclination_deg": ms((g(x, fl, region, b, "inclination_deg_mean (length-weighted, round 2's number)") for x in nets), 1),
                "share_steeper_than_20deg": ms(g(x, fl, region, b, "share_of_length_steeper_than_20deg") for x in nets),
                "share_steeper_than_45deg": ms(g(x, fl, region, b, "share_of_length_steeper_than_45deg") for x in nets),
                "sd_of_depth_about_the_local_sheet_um": ms((g(x, fl, region, b, "sd_of_depth_about_the_local_sheet_um (within 60 um)") for x in nets), 1),
            } for b in BEDS3}
        d["check_against_round2_agrees_in_every_field"] = all(g(x, "check_against_round2", "agree") for x in eight)
        out[design] = d
    (J / "work" / "third3.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    f = lambda x, k="mean": "n/a" if not x else (f"{x['mean']:g} +- {x['sd']:g}" if k == "mean" else f"{x['mean']:g} ({x['least']:g} to {x['most']:g})")  # noqa: E731
    for design, d in out.items():
        print(f"== {design}: {d['fields_3mm']} fields of 3 mm, {d['fields_4mm']} of 4 mm; counts agree with round 2's function: {d['check_against_round2_agrees_in_every_field']}")
        for b in BEDS3:
            c = d["crossings_of_one_bed"][b]
            in_depth = c["lumens_overlap_in_depth_per_field (round 2's count)"]
            print(f"  {b}: en face {f(c['cross_en_face_per_mm2'])} per mm2 | overlap in depth {f(in_depth, 'r')} per field | in space {f(c['lumens_overlap_in_space_per_field'], 'r')} | walls 0-2 um in space {f(c['walls_0_to_2um_apart_in_space_per_field'])} | gap in depth 5 % {f(c['gap_in_depth_um_5_percent_point'])}, median {f(c['gap_in_depth_um_median'])} um")
        for p, v in d["crossings_of_two_labels"].items():
            print(f"  {p}: overlap in depth {f(v['lumens_overlap_in_depth_per_field'], 'r')} per field, in space {f(v['lumens_overlap_in_space_per_field'])}; by ring {v['in_depth_by_ring (0-0.5, 0.5-0.75, 0.75-1, 1-1.5, beyond; sum of the fields)']}")
        for region, r in d.get("inside_the_thickness", {}).items():
            print("  thickness,", region)
            for b in BEDS3:
                x = r[b]
                print(f"    {b}: allowed {f(x['thickness_allowed_um'])} um | centre outside {f(x['share_of_length_with_the_centre_outside'], 'r')} | lumen outside {f(x['share_of_length_with_the_lumen_reaching_outside'])} | farthest above {f(x['farthest_a_lumen_reaches_outside_um (above; below)'][0])}, below {f(x['farthest_a_lumen_reaches_outside_um (above; below)'][1])} um | depth quantiles {x['depth_quantiles_um (1, 5, 25, 50, 75, 95, 99 % of length; mean of the eyes)']}")
            print(f"    intermediate beyond the slab borders: above z_ipl_inl - 9 um {f(r['intermediate']['share_above_z_ipl_inl_less_9um (Optovue: superficial slab)'], 'r')}; below z_ipl_inl + 15.6 um {f(r['intermediate']['share_below_z_ipl_inl_plus_15.6um (Topcon: deep slab)'], 'r')}")
        for region, r in d.get("fill", {}).items():
            print("  fill,", region, {b: f"incl {f(x['inclination_deg'])}, >20 deg {f(x['share_steeper_than_20deg'])}, >45 deg {f(x['share_steeper_than_45deg'])}, sd about sheet {f(x['sd_of_depth_about_the_local_sheet_um'])} um" for b, x in r.items()})


if __name__ == "__main__":
    main()

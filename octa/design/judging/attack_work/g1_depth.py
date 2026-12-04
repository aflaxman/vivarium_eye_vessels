"""G1 (S15): the layer model of section 2 against the slab rules of the instrument's presets, and
the drawn vessels against the limits of 3.4, rule 5.

(a) In which slab does each bed lie by the presets' own rules (physics/design.md, section 2,
    row "slabs"), with the depths of 2.2 (bed 2: z_ipl_inl + 1.5 um; bed 3: z_inl_opl - 1 um; the
    noise of +-5 and +-2 um left out)? The Zeiss rule is 0.7 x (RPE - 110 um) and RPE - 110 um.
    The layer file has one outer boundary, `z_rpe`, which by 2.1 is Bruch's membrane; the
    instrument has RPE and BM 20 um apart. Both readings are given.
(b) Single drawn vessels by 3.4, rule 2: how much of their length has its lower wall below
    z_inl_opl - 6 um (rule 5 then lifts it), and how much ends with less than 6 um of cover or above
    the ILM.
"""
import json, sys
import numpy as np
import speclib as sl
from speclib import UM

out = {}
for seed in (4242, 3011, 3001, 3004):
    eye = sl.Eye(seed)
    row = {}
    for cx, cy, side, name in ((0.0, 0.0, 3.0, "3 mm at the fovea"), (0.0, 0.0, 6.0, "6 mm at the fovea"), (-4.24, 4.24, 3.0, "3 mm temporal-superior")):
        g = np.linspace(-side / 2, side / 2, 400); gx, gy = np.meshgrid(cx + g, cy + g); x, y = gx.ravel(), gy.ravel()
        lay = eye.layers(x, y)
        r = np.hypot(x, y); zone = eye.edge_radius(np.arctan2(y, x))
        b3 = r > eye.edge_radius(np.arctan2(y, x), 32.0)        # bed 3 as the closed contour about the fovea
        b2 = r > eye.edge_radius(np.arctan2(y, x), 20.0)
        z3 = lay["z_inl_opl"] - 1.0 * UM
        z2 = np.clip(lay["z_ipl_inl"] + 1.5 * UM, lay["z_gcl_ipl"] + 0.6 * lay["ipl"], lay["z_ipl_inl"] + 0.45 * lay["inl"])
        res = {}
        for label, rpe in (("z_rpe read as the instrument's RPE", lay["z_rpe"]), ("z_rpe read as Bruch's membrane, RPE 20 um above it", lay["z_rpe"] - 20 * UM)):
            cut = 0.7 * (rpe - 110 * UM); bottom = rpe - 110 * UM
            res[f"Zeiss, {label}"] = dict(bed3_in_superficial_slab=float((z3[b3] < cut[b3]).mean()), bed2_in_superficial_slab=float((z2[b2] < cut[b2]).mean()),
                                          bed3_below_deep_slab=float((z3[b3] > bottom[b3]).mean()), median_um_bed3_below_cut=float(1e3 * np.median((z3 - cut)[b3])))
        cut_t = lay["z_ipl_inl"] + 15.6 * UM
        res["Triton"] = dict(bed3_in_superficial_slab=float((z3[b3] < cut_t[b3]).mean()), bed2_in_superficial_slab=float((z2[b2] < cut_t[b2]).mean()),
                             bed3_below_deep_slab=float((z3[b3] > lay["z_ipl_inl"][b3] + 70.2 * UM).mean()), median_um_bed3_below_cut=float(1e3 * np.median((z3 - cut_t)[b3])))
        cut_a = lay["z_ipl_inl"] - 9 * UM
        res["AngioVue"] = dict(bed3_in_superficial_slab=float((z3[b3] < cut_a[b3]).mean()), bed2_in_superficial_slab=float((z2[b2] < cut_a[b2]).mean()),
                               bed3_below_deep_slab=float((z3[b3] > lay["z_opl_onl"][b3] + 9 * UM).mean()), median_um_bed3_below_cut=float(1e3 * np.median((z3 - cut_a)[b3])))
        res["layers_um_median"] = {k: float(1e3 * np.median(lay[k][b3])) for k in ("z_nfl_gcl", "z_gcl_ipl", "z_ipl_inl", "z_inl_opl", "z_opl_onl", "z_rpe")}
        # drawn vessels in the field
        ves = eye.vessel_samples((cx - side / 2, cx + side / 2, cy - side / 2, cy + side / 2))
        inside = (np.abs(ves["xy"][:, 0] - cx) < side / 2) & (np.abs(ves["xy"][:, 1] - cy) < side / 2)
        w = ves["weight"] * inside
        lower = ves["depth"] + ves["radius"]; limit = ves["z_inl_opl"] - 6 * UM
        lifted = lower > limit
        new_depth = np.where(lifted, limit - ves["radius"], ves["depth"])
        cover = new_depth - ves["radius"]
        res["drawn_vessels"] = dict(mm=float(w.sum()), lower_wall_below_limit_share=float(w[lifted].sum() / w.sum()),
                                    cover_under_6_um_share=float(w[cover < 6 * UM - 1e-9].sum() / w.sum()), lumen_above_ilm_share=float(w[cover < 0].sum() / w.sum()),
                                    centre_above_ilm_share=float(w[new_depth < 0].sum() / w.sum()),
                                    widest_lumen_um=float(2e3 * ves["radius"][inside].max()) if inside.any() else None,
                                    kept_mm=float(w[ves["kept"]].sum()), kept_lifted_share=float(w[ves["kept"] & lifted].sum() / max(w[ves["kept"]].sum(), 1e-9)),
                                    kept_lumen_above_ilm_share=float(w[ves["kept"] & (cover < 0)].sum() / max(w[ves["kept"]].sum(), 1e-9)))
        row[name] = res
    out[f"eye {seed}"] = row
json.dump(out, open("g1_depth.json", "w"), indent=1)
for eye_name, row in out.items():
    for field, res in row.items():
        print(eye_name, "|", field)
        for k in ("Zeiss, z_rpe read as the instrument's RPE", "Zeiss, z_rpe read as Bruch's membrane, RPE 20 um above it", "Triton", "AngioVue"):
            v = res[k]; print(f"    {k:58s} bed 3 in superficial slab {100*v['bed3_in_superficial_slab']:5.1f} %  bed 2 in superficial {100*v['bed2_in_superficial_slab']:5.1f} %  bed 3 below the deep slab {100*v['bed3_below_deep_slab']:4.1f} %  (bed 3 lies {v['median_um_bed3_below_cut']:.1f} um below the cut, median)")
        d = res["drawn_vessels"]; print("    layers (median, um)", {k: round(v) for k, v in res["layers_um_median"].items()})
        print(f"    drawn vessels: {d['mm']:.0f} mm, lower wall below z_inl_opl - 6 um on {100*d['lower_wall_below_limit_share']:.1f} % (kept: {100*d['kept_lifted_share']:.1f} %), cover under 6 um after lifting {100*d['cover_under_6_um_share']:.1f} %, lumen above the ILM {100*d['lumen_above_ilm_share']:.1f} % (kept: {100*d['kept_lumen_above_ilm_share']:.1f} %), widest {d['widest_lumen_um']:.0f} um")

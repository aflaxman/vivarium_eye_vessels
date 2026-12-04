"""Print what a floor fit found (out/fit_vl_DEVICE[tag].json): python -I -B show_fit.py DEVICE [tag]"""
import json, sys
from pathlib import Path
d = sys.argv[1]
tag = sys.argv[2] if len(sys.argv) > 2 else ""
r = json.loads((Path(__file__).resolve().parent / "out" / f"fit_vl_{d}{tag}.json").read_text())
print("==", d, tag, "steps:", [k for k in r if k in ("baseline", "white", "inner", "deep_gain", "outer", "residue", "gains", "final", "white_check", "export_giarratano")])
for step in ("white", "inner", "deep_gain", "outer", "residue", "gains"):
    s = r.get(step)
    if not s:
        continue
    extra = ""
    if "best_in_the_family_of_the_specification" in s:
        b = s["best_in_the_family_of_the_specification"]
        extra = f" | family of 3.9: {b['numbers']} cost {b['cost']:.2f}"
    print(f"  {step}: {s.get('numbers')} cost {s.get('cost')}{extra}"[:400])
def show(table, keys):
    for k in keys:
        e = table.get(k)
        if not e:
            continue
        sim = e["rendered"].get("median")
        real = e.get("real", {})
        print(f"    {k}: {sim:.4g}" + (f" | real {real['median']:.4g} (sd {real.get('robust_sd', float('nan')):.3g}) miss {e.get('miss_in_real_sd', float('nan')):+.1f} SD" if real else ""))
KEYS = ["superficial.V", "superficial.cont_W", "superficial.cont_floor_level", "superficial.cont_floor_grain", "superficial.extra_absres_mean", "superficial.extra_absres_p90", "superficial.cont_black_share", "superficial.zone_mean_rel", "superficial.zone_sd_rel", "superficial.ring_mean_rel", "superficial.ring_sd_rel", "superficial.ridge_brightness_rel", "superficial.ridge_gap_rel", "superficial.wide_grain_cv", "superficial.ridge_beading_cv", "superficial.ridge_fwhm_um", "superficial.grey_p50_rel",
        "deep.cont_W", "deep.cont_floor_level", "deep.cont_floor_grain", "deep.extra_absres_mean", "deep.cont_black_share", "deep.ridge_brightness_rel", "deep.ridge_gap_rel", "deep.ridge_beading_cv", "deep.ridge_fwhm_um", "deep.grey_p50_rel", "deep.zone_mean_rel", "deep.zone_sd_rel", "deep.pair_copy_of_wide_vessels", "deep.pair_deep_on_wide", "deep.pair_correlation", "deep.grey_black_share", "all.ridge_brightness_rel"]
for name in ("baseline", "final"):
    if name in r:
        print(" ", name, "numbers:", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r[name]["numbers"].items() if k in ("white", "inner.cells_per_um", "inner.scale_per_um", "inner.offset", "outer.cells_per_um", "outer.scale_per_um", "local_amount", "removal_residue", "gain.deep", "gain.all", "speckle_cv", "speckle_pairs")})
        show(r[name]["table"], KEYS)
if "white_check" in r:
    print("  white_check:", json.dumps(r["white_check"])[:700])
if "export_giarratano" in r:
    print("  export_giarratano:", json.dumps(r["export_giarratano"])[:500])

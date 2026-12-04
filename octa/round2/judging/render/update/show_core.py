"""Print the table of a joint fit (out/fit_core_DEVICE.json): python -I -B show_core.py DEVICE [least=N]"""
import json, sys
from pathlib import Path
d = sys.argv[1]
r = json.loads((Path(__file__).resolve().parent / "out" / f"fit_core_{d}.json").read_text())
print(d, "chosen", r.get("chosen"), "| real", {k: (round(v["median"], 4), round(v["sd"], 4)) for k, v in r.get("real", {}).items()}, "| beside", {k: round(v["median"], 3) for k, v in r.get("real_beside", {}).items() if k in ("ridge_fwhm_um", "ridge_brightness_p10_rel", "ridge_brightness_p90_rel")})
rows = sorted(r.get("table", []), key=lambda e: (e["pairs"], -e["b"], e["cv"]))
for e in rows:
    print(f"  P {e['pairs']} b {e['b']:.2f} cv {e['cv']:.2f}: grain {e.get('wide_grain_cv', float('nan')):.4f} ({e.get('miss_wide_grain_cv', float('nan')):+.1f}) bead {e.get('ridge_beading_cv', float('nan')):.4f} ({e.get('miss_ridge_beading_cv', float('nan')):+.1f}) ridges {e.get('ridge_brightness_rel', float('nan')):.4f} ({e.get('miss_ridge_brightness_rel', float('nan')):+.1f}) width {e.get('ridge_fwhm_um', float('nan')):.1f} p10 {e.get('ridge_brightness_p10_rel', float('nan')):.3f} p90 {e.get('ridge_brightness_p90_rel', float('nan')):.3f} | cost {e['cost']:.2f}")

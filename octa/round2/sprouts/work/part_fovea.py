"""Part B of measured.json: the fovea by the judge's code (m24): mine on eight eyes, round 1 "units" on eye 6001."""
import json, sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/work")
import fovea_cmp as F
R = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/"
def row(prefix, design):
    res = F.fovea(prefix, design)
    bands, rings = res["bands"], res["rings"]
    keys = list(bands.keys())
    plateau = float(np.mean([F.b12(bands[k]) for k in keys if k.startswith(("400", "600", "800"))]))
    first = F.b12(bands[[k for k in keys if k.startswith("0") and "200" in k][0]])
    r = res["ring"]
    return dict(zone_area_mm2=res["zone_area_mm2"], declared_area_mm2=res["declared"].get("area_mm2"), zone_over_declared=res["declared"].get("measured_over_declared_area"),
                deepest_vessel_inside_declared_um=res["declared"].get("deepest_vessel_inside_um"), acircularity_10um=res["acircularity"], axis_ratio=res["axis_ratio"],
                largest_circle_um={k.strip(): v for k, v in res["by_bed"].items()}, B1_svp_first_45um=bands[keys[0]].get("capillaries_superficial"), B2_first_200um_over_plateau=first / plateau,
                B3_ring_300_400um=F.b12(rings[[k for k in rings if k.startswith("300-400")][0]]), B3_ring_400_800um=F.b12(rings[[k for k in rings if k.startswith("400-800")][0]]),
                ring_length_mm=r.get("length_mm"), ring_share_superficial=(r.get("share_by_bed") or {}).get("superficial"))
out = {"sprouts": {}, "units_round1": {}}
for seed in range(6001, 6009):
    out["sprouts"][str(seed)] = row(R + f"networks/eye{seed}_3mm_fovea", "sprouts")
    print(seed, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in out["sprouts"][str(seed)].items()}, flush=True)
out["units_round1"]["6001"] = row(R + "work/units_nets/6001_f3", "units")
print("units 6001", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in out["units_round1"]["6001"].items()})
def mean(key):
    vals = [v[key] for v in out["sprouts"].values() if isinstance(v.get(key), (int, float))]
    return [float(np.mean(vals)), float(np.std(vals, ddof=1))] if vals else None
out["sprouts_mean_sd"] = {k: mean(k) for k in out["sprouts"]["6001"] if k != "largest_circle_um"}
out["sprouts_mean_sd"]["largest_circle_um"] = {b: [float(np.mean([v["largest_circle_um"][b] for v in out["sprouts"].values() if v["largest_circle_um"].get(b)])), float(np.std([v["largest_circle_um"][b] for v in out["sprouts"].values() if v["largest_circle_um"].get(b)], ddof=1))] for b in out["sprouts"]["6001"]["largest_circle_um"]}
print("mean", out["sprouts_mean_sd"])
json.dump(out, open(R + "work/parts/fovea.json", "w"), indent=1, default=float)

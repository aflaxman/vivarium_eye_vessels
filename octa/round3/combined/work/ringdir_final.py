"""ringdir_final.py : the one code (measure/ringdir.py) on the eight delivered networks beside the tracings of regions 1 to 30 -> measured/ringdir.json"""
import json, sys
import numpy as np
sys.path.insert(0, "measure")
import ringdir as RD
R = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/"
t = json.load(open(R + "work/ringdir_trace.json"))
keys = [f"cos2_{lo}_{hi}um" for lo, hi in RD.BANDS]
rows = {}
for seed in range(6001, 6009):
    r = RD.measure(RD.draw(R + f"networks/eye{seed}_3mm_fovea"))
    rows[str(seed)] = {k: (None if r is None or r.get(k) is None else round(float(r[k]), 3)) for k in keys}
out = {"definition": "cos^2 between a thin vessel of a drawing (9.9 um per pixel, strokes of 16 um) and the direction away from the zone, by bands of distance from the zone in um; 1 is a spoke, 0 runs round, 0.5 no order (measure/ringdir.py)",
       "tracings_regions_1_to_30_with_a_zone": {"regions": t["regions_with_a_zone"], **{k: dict(mean=t["summary"][k]["mean_over_pictures"], sd=t["summary"][k]["sd"]) for k in keys}},
       "combined_eight_eyes": {k: dict(mean=round(float(np.mean([rows[s][k] for s in rows if rows[s][k] is not None])), 3), sd=round(float(np.std([rows[s][k] for s in rows if rows[s][k] is not None])), 3)) for k in keys},
       "combined_by_eye": rows,
       "round_2_by_the_same_code_eye_6001 (first builder, log 13:04)": {"sprouts": {"cos2_0_100um": 0.192, "cos2_0_300um": 0.453}, "lobules": {"cos2_0_100um": 0.368, "cos2_0_300um": 0.421}}}
json.dump(out, open(R + "measured/ringdir.json", "w"), indent=1)
print(json.dumps({"tracings": {k[5:-2]: out["tracings_regions_1_to_30_with_a_zone"][k] for k in keys}, "combined": {k[5:-2]: out["combined_eight_eyes"][k] for k in keys}}))

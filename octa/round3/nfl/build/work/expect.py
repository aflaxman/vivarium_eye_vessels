"""What rule 2.2 gives by itself, eye by eye (no network is read): the target length of the bed of the nerve fibre layer
from the layer model and the traits, as a mean over the ring 0.5 to 1.4 mm, its four sides, the 3 mm field, and the window
of 1 x 1 mm at (2, 0); and the same for eye 6001 with single traits set to the mean eye's, to say which number sets it."""
import json, sys
import numpy as np
import nfl as NF
from beds import PARAMS

S = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad"
g = 0.01
gx, gy = np.meshgrid(np.arange(-1.5 + g / 2, 2.5, g), np.arange(-1.5 + g / 2, 1.5, g))
gx, gy = gx.ravel(), gy.ravel()
r = np.hypot(gx, gy)
ang = np.degrees(np.arctan2(gy, gx))
regions = {
    "field 3 mm": (np.abs(gx) <= 1.5) & (np.abs(gy) <= 1.5),
    "ring": (r >= 0.5) & (r < 1.4),
    "ring nasal": (r >= 0.5) & (r < 1.4) & (np.abs(ang) <= 45),
    "ring temporal": (r >= 0.5) & (r < 1.4) & (np.abs(ang) >= 135),
    "ring superior": (r >= 0.5) & (r < 1.4) & (ang > 45) & (ang < 135),
    "ring inferior": (r >= 0.5) & (r < 1.4) & (ang < -45) & (ang > -135),
    "window (2, 0)": (np.abs(gx - 2.0) <= 0.5) & (np.abs(gy) <= 0.5),
}


def rule(eye, q=PARAMS["nfl"]):
    model = NF.Model(eye, q)
    present, per_sheet, nfl = model.target(gx, gy)
    total = per_sheet.sum(axis=0)
    return {k: dict(mm_per_mm2=round(float(total[m].mean()), 2), nfl_um=round(float(nfl[m].mean()), 1), present=round(float(present.any(axis=0)[m].mean()), 2)) for k, m in regions.items()}


out = {}
eyes = {}
for seed in list(range(6001, 6009)):
    eyes[seed] = json.load(open(f"{S}/octa/round3/combined/networks/eye{seed}_3mm_fovea.json"))["traits"]
    out[str(seed)] = dict(traits=dict(density_x_bed=round(eyes[seed]["density"] * eyes[seed]["density_bed"][0], 3), nfl_scale=round(eyes[seed]["nfl_scale"], 3)), rule=rule(eyes[seed]))
print(f"{'eye':>6} {'dens':>5} {'nfl_s':>5} | " + " | ".join(f"{k:>14}" for k in regions))
for seed, v in out.items():
    print(f"{seed:>6} {v['traits']['density_x_bed']:5.2f} {v['traits']['nfl_scale']:5.2f} | " + " | ".join(f"{v['rule'][k]['mm_per_mm2']:6.2f} ({v['rule'][k]['nfl_um']:4.1f})" for k in regions))
mean = {k: float(np.mean([out[str(s)]["rule"][k]["mm_per_mm2"] for s in range(6001, 6009)])) for k in regions}
sd = {k: float(np.std([out[str(s)]["rule"][k]["mm_per_mm2"] for s in range(6001, 6009)], ddof=1)) for k in regions}
print(f"{'mean':>6} {'':>11} | " + " | ".join(f"{mean[k]:6.2f} +- {sd[k]:4.2f}" for k in regions))
out["mean_of_eight"], out["sd_of_eight"] = mean, sd
# eye 6001 with traits of the mean eye, one at a time
variants = {"6001 as it is": {}, "6001, nfl_scale 1": dict(nfl_scale=1.0), "6001, density 1": dict(density=1.0, density_bed=[1.0, 1.0, 1.0, 1.0]),
            "6001, nfl_scale 1 and density 1": dict(nfl_scale=1.0, density=1.0, density_bed=[1.0, 1.0, 1.0, 1.0]), "6001, nfl_scale 0.9": dict(nfl_scale=0.9)}
out["eye_6001_with_other_traits"] = {}
for name, change in variants.items():
    v = rule({**eyes[6001], **change})
    out["eye_6001_with_other_traits"][name] = v
    print(f"{name:>32} | " + " | ".join(f"{v[k]['mm_per_mm2']:6.2f} ({v[k]['nfl_um']:4.1f})" for k in regions))
# the numbers of the rule: threshold and rise
for name, change in {"threshold 17.9 -> 20 um": dict(sheets_um=(20.0, 62.0, 125.0)), "threshold 17.9 -> 16 um": dict(sheets_um=(16.0, 62.0, 125.0)), "rise 24 -> 30 um": dict(rise_um=30.0), "rise 24 -> 18 um": dict(rise_um=18.0)}.items():
    rows = [rule(eyes[s], {**PARAMS["nfl"], **change}) for s in range(6001, 6009)]
    m = {k: float(np.mean([row[k]["mm_per_mm2"] for row in rows])) for k in regions}
    out.setdefault("mean_of_eight_with_another_number", {})[name] = m
    print(f"{name:>32} | " + " | ".join(f"{m[k]:6.2f}       " for k in regions))
json.dump(out, open(sys.argv[1], "w"), indent=1)

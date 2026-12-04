"""Traits of the eyes of seeds 1 to 4000, from plexus.anatomy alone (no growth)."""
import json, time
import numpy as np
from vivarium_eye_vessels.retina import plexus
import chk_lib as L

p = plexus.parameters()
t0 = time.perf_counter()
rows = []
for seed in range(1, 4001):
    anat = plexus.anatomy(np.random.default_rng(seed), p)
    eye = anat["eye"]
    rows.append((eye["caliber"], eye["vein_to_artery"], eye["faz_radius"], L.faz_area(anat["faz"], 2000), eye["h_macula"]))
seconds = time.perf_counter() - t0
a = np.array(rows)
names = ["caliber", "vein_to_artery", "faz_radius", "faz_planned_area_mm2", "h_macula"]
out = {"seconds_per_eye": seconds / 4000}
for k, name in enumerate(names):
    v = a[:, k]
    out[name] = dict(mean=float(v.mean()), sd=float(v.std(ddof=1)), min=float(v.min()), max=float(v.max()), median=float(np.median(v)))
# the six and the twelve
six = a[2000:2006]  # seeds 2001..2006 are rows 2000..2005
twelve = a[2000:2012]
out["six"] = {name: dict(mean=float(six[:, k].mean()), min=float(six[:, k].min()), max=float(six[:, k].max())) for k, name in enumerate(names)}
out["twelve"] = {name: dict(mean=float(twelve[:, k].mean()), min=float(twelve[:, k].min()), max=float(twelve[:, k].max())) for k, name in enumerate(names)}
out["second_six"] = {name: dict(mean=float(a[2006:2012, k].mean()), min=float(a[2006:2012, k].min()), max=float(a[2006:2012, k].max())) for k, name in enumerate(names)}
# runs of six consecutive seeds with a mean caliber as high as that of 2001-2006
cal = a[:, 0]
run = np.convolve(cal, np.ones(6) / 6, mode="valid")
out["share_of_runs_of_six_with_mean_caliber_as_high"] = float((run >= six[:, 0].mean()).mean())
out["share_of_eyes_with_zone_smaller_than_largest_of_six"] = float((a[:, 2] < six[:, 2].max()).mean())
out["share_of_runs_of_six_with_all_zones_below_population_mean"] = float(
    np.mean([np.all(a[i:i + 6, 2] < a[:, 2].mean()) for i in range(len(a) - 5)])
)
out["share_caliber_at_upper_limit"] = float((cal > np.exp(0.055 * 2.0) - 1e-9).mean())
out["caliber_upper_limit"] = float(np.exp(0.055 * 2.0))
out["six_calibers"] = six[:, 0].tolist()
out["twelve_faz_radius"] = twelve[:, 2].tolist()
json.dump(out, open(L.OUT / "population.json", "w"), indent=1)
print(json.dumps(out, indent=1))

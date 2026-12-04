"""Are the traits of consecutive seeds independent? Autocorrelation of the trait variates
over seeds 1 to 4000 and the spread of block means against what independence gives."""
import json
import numpy as np
from vivarium_eye_vessels.retina import plexus

p = plexus.parameters()
names = ("caliber", "faz_radius", "h_macula", "vein_to_artery")
rows = []
for seed in range(1, 6001):
    eye = plexus.anatomy(np.random.default_rng(seed), p)["eye"]
    rows.append([eye[k] for k in names])
a = np.array(rows)
np.save("out/traits_6000.npy", a)
out = {}
for k, name in enumerate(names):
    v = a[:, k]
    z = (v - v.mean()) / v.std()
    acf = {lag: float(np.mean(z[:-lag] * z[lag:])) for lag in (1, 2, 3, 6, 12, 24)}
    blocks = {}
    for size in (6, 24):
        means = v[: len(v) // size * size].reshape(-1, size).mean(axis=1)
        blocks[size] = {"sd_of_block_means": float(means.std(ddof=1)), "expected_if_independent": float(v.std(ddof=1) / np.sqrt(size)), "blocks": int(len(means))}
    out[name] = {"mean": float(v.mean()), "sd": float(v.std(ddof=1)), "autocorrelation": acf, "block_means": blocks, "block_3001_3024_mean": float(v[3000:3024].mean()), "z_of_that_block": float((v[3000:3024].mean() - v.mean()) / (v.std(ddof=1) / np.sqrt(24))), "block_2001_2006_mean": float(v[2000:2006].mean()), "z_of_2001_2006": float((v[2000:2006].mean() - v.mean()) / (v.std(ddof=1) / np.sqrt(6)))}
print(json.dumps(out, indent=1))
json.dump(out, open("out/seed_correlation.json", "w"), indent=1)

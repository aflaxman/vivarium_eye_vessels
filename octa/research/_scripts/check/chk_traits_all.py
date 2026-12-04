"""Every trait of the six eyes against the eyes of seeds 1 to 4000: how unusual is the draw?"""
import json
import numpy as np
from vivarium_eye_vessels.retina import plexus

p = plexus.parameters()
names = None
rows = []
for seed in range(1, 4001):
    anat = plexus.anatomy(np.random.default_rng(seed), p)
    eye = dict(anat["eye"])
    eye["disc_x"], eye["disc_y"], eye["disc_radius"], eye["cup_radius"] = float(anat["disc"][0]), float(anat["disc"][1]), float(anat["disc_radius"]), float(anat["cup_radius"])
    if names is None:
        names = sorted(eye)
    rows.append([eye[k] for k in names])
a = np.array(rows)
out = {}
for k, name in enumerate(names):
    v = a[:, k]
    six, second = v[2000:2006], v[2006:2012]
    run = np.convolve(v, np.ones(6) / 6, mode="valid")
    hi = float((run >= six.mean()).mean()); lo = float((run <= six.mean()).mean())
    out[name] = dict(population_mean=float(v.mean()), population_sd=float(v.std(ddof=1)), six_mean=float(six.mean()), six_min=float(six.min()), six_max=float(six.max()), second_six_mean=float(second.mean()), z_of_six_mean=float((six.mean() - v.mean()) / (v.std(ddof=1) / np.sqrt(6))), share_of_runs_of_six_as_extreme=min(hi, lo))
json.dump(out, open("out/traits_all.json", "w"), indent=1)
for name, r in out.items():
    print(f"{name:26s} pop {r['population_mean']:.4f} +/- {r['population_sd']:.4f} | six {r['six_mean']:.4f} ({r['six_min']:.4f} to {r['six_max']:.4f}) | second six {r['second_six_mean']:.4f} | z of the mean of six {r['z_of_six_mean']:+.2f} | runs as extreme {100 * r['share_of_runs_of_six_as_extreme']:.1f} %")

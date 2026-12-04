"""E6, one design: sector means of the layer model of DESIGN over ungrown eyes.

    python e6_layers_one.py DESIGN PROTO_DIR OUT_JSON FIRST_SEED N_EYES

ETDRS sectors as Najeeb 2022: centre r < 0.5 mm, inner ring 0.5 to 1.5 mm, outer ring 1.5 to
3 mm, quadrants bounded by the diagonals (right eye: nasal is +x). Thickness in um.
"""

import json
import sys

import numpy as np

design, proto, out_path, first, count = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
sys.path.insert(0, proto)
from vivarium_eye_vessels.retina import plexus  # noqa: E402

import layers as model  # noqa: E402

step = 0.05
g = np.arange(-3.0 + step / 2, 3.0, step)
X, Y = np.meshgrid(g, g)
x, y = X.ravel(), Y.ravel()
r = np.hypot(x, y)
ang = np.degrees(np.arctan2(y, x)) % 360.0
quad = np.where((ang < 45) | (ang >= 315), "nas", np.where(ang < 135, "sup", np.where(ang < 225, "temp", "inf")))
sector = np.where(r < 0.5, "centre", np.where(r < 1.5, "inner_", np.where(r < 3.0, "outer_", "")))
sector = np.array([s + q if s.endswith("_") else s for s, q in zip(sector, quad)])
names = ["centre"] + [f"{ring}_{q}" for ring in ("inner", "outer") for q in ("sup", "nas", "inf", "temp")]
LAYERS = ("nfl", "gcl", "ipl", "inl", "opl")
# a line along the horizontal meridian, for the profile and the pit
line = np.round(np.arange(-3.0, 3.0001, 0.05), 4)

per_eye = {name: {k: [] for k in LAYERS} for name in names}
profiles = {k: [] for k in LAYERS}
for seed in range(first, first + count):
    with np.errstate(all="ignore"):
        anat = plexus.anatomy(np.random.default_rng(seed), plexus.parameters(None))
    if design == "mesh":
        lay = model.Layers(seed, anat)
        t = lay.thickness(np.column_stack([x, y]))
        tl = lay.thickness(np.column_stack([line, np.zeros_like(line)]))
        scale = 1.0
    elif design == "units":
        eye = model.eye_traits(seed, anat)
        t = model.layers(x, y, eye)
        tl = model.layers(line, np.zeros_like(line), eye)
        scale = 1000.0
    else:
        lay = model.Layers(anat, seed)
        t = lay.thickness(x, y)
        tl = lay.thickness(line, np.zeros_like(line))
        scale = 1000.0
    for k in LAYERS:
        v = scale * np.asarray(t[k], float)
        for name in names:
            per_eye[name][k].append(float(v[sector == name].mean()))
        profiles[k].append((scale * np.asarray(tl[k], float)).tolist())

out = {
    "design": design,
    "seeds": [first, first + count - 1],
    "sector_mean": {n: {k: float(np.mean(per_eye[n][k])) for k in LAYERS} for n in names},
    "sector_sd_between_eyes": {n: {k: float(np.std(per_eye[n][k], ddof=1)) for k in LAYERS} for n in names},
    "line_mm": line.tolist(),
    "profile_mean": {k: np.mean(profiles[k], axis=0).tolist() for k in LAYERS},
}
json.dump(out, open(out_path, "w"))
print(design, "done", count, "eyes")

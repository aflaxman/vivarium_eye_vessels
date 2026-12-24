"""asked_map.py EYE: what the layer model asks of the intermediate bed over the fine mesh, uneven from place to place, on a coarse map; and the share of the mesh with under 3."""

import sys

import numpy as np
from common import eye, plan_of

from vivarium_eye_vessels.retina import tissue

for seed in [int(w) for w in sys.argv[1:]]:
    state, _ = eye(seed)
    plan = plan_of(seed)
    p, key = plan.params, tissue.seed_key(seed)
    x, y = np.meshgrid(np.arange(-10.5, 10.6, 0.5), np.arange(-8.0, 8.1, 0.5))
    waves = tissue.waves(key, tissue.STREAMS["patch"], p["density_lengths"], component=1)
    asked = plan.layers.bed_length(2, x, y) * np.exp(p["density_noise"] * np.clip(tissue.noise(np.stack([x, y], -1), waves), -2, 2))
    ax, ay = state["params"]["fine_axes"]
    inside = (x / (ax - 0.2)) ** 2 + (y / (ay - 0.2)) ** 2 <= 1
    print(f"eye {seed}: under 3 on {(asked[inside] < 3).mean():.2f} of the fine mesh, 3 to 8.5 on {((asked[inside] >= 3) & (asked[inside] < 8.5)).mean():.2f}")
    print("      " + " ".join(f"{v:5.1f}" for v in x[0, ::2]))
    for row in range(len(y) - 1, -1, -2):
        print(f"{y[row, 0]:5.1f} " + " ".join(f"{v:5.1f}" if i else "    ." for v, i in zip(asked[row, ::2], inside[row, ::2])))

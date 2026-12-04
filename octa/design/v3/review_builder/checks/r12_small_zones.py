"""In how many eyes has the chain of the ring fewer than 180 nodes (3.2, step 4: n = max(24, round(U / 0.010)), U the
perimeter of the polygon of the declared outline)? Step 9h cuts the directions into 720 bins and samples a piece at five
points, so a chain of n nodes has 4 n samples at equal angles: with n < 180 some bin holds no sample of the chain, and
the first grown capillary within 80 um takes the role of the ring there. The declared outline by the rule of 2.4,
item 3, written out on the base's Layers (as in r05), on eyes that are not grown."""
import sys

import numpy as np

from vivarium_eye_vessels.retina import layers as L
from vivarium_eye_vessels.retina import tissue


def inner_edge(model, extra_um, spacing):
    relative = model.params["ring_wobble"][0]
    smooth = model._line(np.linspace(0, 2 * np.pi, 73)[:-1], extra_um)
    count = max(12, int(round(2 * np.pi * smooth.mean() / spacing)))
    theta = 2 * np.pi * (np.arange(count) + model.traits["ring_phase"]) / count
    radius = model._line(theta, extra_um)
    noise = tissue.noise(np.stack([radius * np.cos(theta), radius * np.sin(theta)], axis=-1), model._ring_noise)
    local = (model.traits["t_crit"] + extra_um) * (1.0 + relative * noise)
    radius = model._contour(theta, local, capped=extra_um <= 0.0)
    return np.column_stack([radius * np.cos(theta), radius * np.sin(theta)])


def chain_nodes(seed):
    with np.errstate(all="ignore"):
        outline = inner_edge(L.Layers.of_seed(seed), 0.0, 0.032)
    order = np.argsort(np.arctan2(outline[:, 1], outline[:, 0]))
    outline = outline[order]
    perimeter = np.hypot(*(outline - np.roll(outline, 1, axis=0)).T).sum()
    return max(24, int(round(perimeter / 0.010))), perimeter


first, count = int(sys.argv[1]), int(sys.argv[2])
nodes = np.array([chain_nodes(seed)[0] for seed in range(first, first + count)])
print(f"{count} eyes from seed {first}: chain nodes by rule: least {nodes.min()}, median {int(np.median(nodes))}, most {nodes.max()}; "
      f"eyes with fewer than 180: {int((nodes < 180).sum())} ({(nodes < 180).mean():.3f}); fewer than 170: {int((nodes < 170).sum())}; "
      f"fewer than 150: {int((nodes < 150).sum())}")
for seed in range(6001, 6009):
    n, perimeter = chain_nodes(seed)
    print(f"eye {seed}: perimeter of the declared outline by the base's layer model {perimeter:.4f} mm, chain nodes {n}, "
          f"samples of the chain {4 * n} for 720 bins")

"""Test 5 of version 3: "read as lines, inner_edge(32, 0.042) lies outside inner_edge(2, 0.040) and that outside
inner_edge(0, 0.032) in 720 directions of 20 eyes". The rule of 2.4, item 3, written out on the base's Layers
(its private line search and ring noise; nothing of the worktree is changed), on eyes that are not grown."""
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


def as_line(polygon, theta):
    angle = np.arctan2(polygon[:, 1], polygon[:, 0])
    order = np.argsort(angle)
    return np.interp(theta, angle[order], np.hypot(polygon[order, 0], polygon[order, 1]), period=2 * np.pi)


theta = -np.pi + 2 * np.pi * (np.arange(720) + 0.5) / 720
first, count = int(sys.argv[1]), int(sys.argv[2])
bad_02, bad_232, worst_02, worst_232 = 0, 0, np.inf, np.inf
for seed in range(first, first + count):
    with np.errstate(all="ignore"):
        model = L.Layers.of_seed(seed)
        r0, r2, r32 = (as_line(inner_edge(model, e, s), theta) for e, s in ((0.0, 0.032), (2.0, 0.040), (32.0, 0.042)))
    d02, d232 = 1e3 * (r2 - r0), 1e3 * (r32 - r2)
    bad_02 += int((d02 < 0).any())
    bad_232 += int((d232 < 0).any())
    worst_02, worst_232 = min(worst_02, d02.min()), min(worst_232, d232.min())
    if seed < first + 20 or (d02 < 0).any():
        print(f"seed {seed}: outline mean radius {r0.mean():.3f} mm; line of 2 um less the outline, um: min {d02.min():.2f} median {np.median(d02):.2f}; "
              f"directions in which it lies inside: {int((d02 < 0).sum())} of 720; line of 32 um less that of 2 um: min {d232.min():.1f}")
print(f"{count} eyes from seed {first}: eyes in which the line of 2 um lies inside the outline somewhere: {bad_02} (deepest {worst_02:.2f} um); "
      f"in which the line of 32 um lies inside that of 2 um: {bad_232} (least distance {worst_232:.1f} um)")

"""The test proposed in the place of test 5: are the SMOOTH lines nested, zone_radius(theta, 0) <= zone_radius(theta, 2)
<= zone_radius(theta, 32), in 720 directions, wherever none is NaN? The base's public `Layers.zone_radius`, eyes that
are not grown. Arguments: first seed, number of eyes."""
import sys

import numpy as np

from vivarium_eye_vessels.retina import layers as L

theta = -np.pi + 2 * np.pi * (np.arange(720) + 0.5) / 720
first, count = int(sys.argv[1]), int(sys.argv[2])
broken, least_02, least_232, with_nan = 0, np.inf, np.inf, 0
for seed in range(first, first + count):
    model = L.Layers.of_seed(seed)
    r0, r2, r32 = (model.zone_radius(theta, extra) for extra in (0.0, 2.0, 32.0))
    there = np.isfinite(r0) & np.isfinite(r2) & np.isfinite(r32)
    with_nan += int((~there).any())
    d02, d232 = (r2 - r0)[there], (r32 - r2)[there]
    broken += int((d02 < 0).any() or (d232 < 0).any())
    if there.any():
        least_02, least_232 = min(least_02, d02.min()), min(least_232, d232.min())
print(f"{count} eyes from seed {first}: eyes in which a smooth line lies inside the one before it somewhere: {broken}; "
      f"least distance of the line of 2 um from that of 0, um: {1e3 * least_02:.3f}; of 32 um from that of 2 um: {1e3 * least_232:.2f}; "
      f"eyes with a direction in which a line is NaN: {with_nan}")

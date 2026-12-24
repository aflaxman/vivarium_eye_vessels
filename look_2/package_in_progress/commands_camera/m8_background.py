"""background_most: "so that a wide bright vessel does not take its own brightness away" (presets.Display, processed, docs/model.md 13.3, README of a data set).
What the display of plex_3mm_matched leaves of a band of 1 V, by its width, with the level and without it."""
from common import *
own = presets.PRESETS["plex_3mm_matched"].display
free = dataclasses.replace(own, background_most=0.0)
for width in (1, 2, 4, 8, 20, 60):
    d = np.zeros((300, 300)); d[:, 150 - width // 2: 150 - width // 2 + width] = 1.0
    row = [acq.processed(d, one, 1.0, 10.0)[150, 150] for one in (own, free)]
    print(f"a band of 1 V, {width * 10:3d} um wide: {row[0]:.2f} V left at its middle with the level, {row[1]:.2f} V without; white is {own.white} V")

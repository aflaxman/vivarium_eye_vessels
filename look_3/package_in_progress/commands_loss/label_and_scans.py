"""What the label expects of a deep slab under a wide vessel and what scans show in the mean, with a loss: label_and_scans.py [LOSS]
A vessel of 60 um along a row, deep vessels that cross it, on the presets of the package with the small pattern of the tests."""
import dataclasses
import sys

import numpy as np
from octa_helpers import ARTERY, FLAT, PATTERN, network, vessel

from vivarium_eye_vessels.octa import labels as lb
from vivarium_eye_vessels.octa.acquire import acquire
from vivarium_eye_vessels.octa.presets import PRESETS, preset
from vivarium_eye_vessels.octa.randomise import Acquisition
from vivarium_eye_vessels.octa.scene import build_scene

loss = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
tables = network(
    [
        vessel((0.0, 0.2), 0.0, 60.0, 45.0, kind=ARTERY),
        vessel((0.0, -0.2), 0.0, 8.0, 45.0),
        vessel((-0.25, 0.0), 90.0, 30.0, 150.0, kind=ARTERY, bed=3),
        vessel((0.0, 0.0), 90.0, 10.0, 150.0, bed=3),
    ]
)
scan = Acquisition(motion=0.0)
for name in ("plex_3mm", "angiovue_3mm", "plex_3mm_matched"):
    device = preset(name, **PATTERN)
    device = dataclasses.replace(device, removal_loss=loss, looks_max=40.0)
    made = build_scene(*tables, FLAT, device)
    shots = [acquire(made, seed, scan) for seed in range(1, 61)]
    unit = shots[0].record["plateau_gain"]
    share = np.mean([shot.record["lost_to_removal"]["deep"] for shot in shots], axis=0)
    a_scans = lb._scan_of(made, shots[0], scan, made.kept(("x",), lambda: lb._vessels(made, (0, 1))))
    above = lb._expected(a_scans, ("above", "deep"))
    expected = loss * np.minimum(made.grid.at_a_scans(above), 1.0)
    rows = {"on the axis": 29, "16 um from it": 31, "28 um from it": 32, "beside it": 40, "over the capillary": 70}
    print(name, f"V = {unit:.3f}")
    for words, row in rows.items():
        print(f"  {words}: lost in the mean of 60 scans {share[row, 20:80].mean():.4f}, by the label {expected[row, 20:80].mean():.4f}")
    linear = np.mean([shot.linear["deep"] for shot in shots], axis=0)
    of_slab = lb._of_slab(a_scans, "deep")
    e = made.grid.at_a_scans(of_slab.gain * of_slab.expected)
    for column, words in ((25, "a deep vessel of 30 um"), (50, "one of 10 um")):
        shown = {row: float(linear[row, column]) for row in (10, 29, 30)}
        said = {row: float(e[row, column]) for row in (10, 29, 30)}
        print(f"  {words}: scans {shown}, label {said}")
    noise = np.quantile([shot.linear["deep"] for shot in shots], 0.975, axis=0)
    print(f"  noise, 97.5 of 100: under the vessel {noise[29, 60:95].mean():.4f}, beside it {noise[45:55, 60:95].mean():.4f}; level of the label {of_slab.level[29, 60:95].mean():.4f} and {of_slab.level[45:55, 60:95].mean():.4f}")

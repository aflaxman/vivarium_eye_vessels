"""E11: can a tie of a given lumen carry the blood of one feeding or draining cell?

Pressure drop and mean speed in a straight tie, with the viscosity law of the growth
prototype's hemo.py (Pries and Secomb, in vivo), for the flow of one cell of the lattice of
places (2 pitch^2 of tissue at a given flow per area).
"""
import json
import sys

import numpy as np

sys.path.insert(0, sys.argv[1])
import hemo  # noqa: E402

MMHG = 133.322
flow_per_area_ul_min = 0.16          # uL/min per mm2: the macular flow per area used in E4
pitch = 0.25
cell_flow = flow_per_area_ul_min / 60.0 * 2.0 * pitch**2   # mm3/s for all three beds of a cell
out = {"cell_flow_pl_s": cell_flow * 1e6, "ties": []}
cases = [
    ("arterial tie, all beds of the cell", 1.0, (8.4, 10.9, 12.0)),
    ("diving arteriole, beds 2 and 3", 2.0 / 3.0, (8.4, 10.9)),
    ("terminal arteriole of the deep bed, one of 2.4 per cell", 1.0 / 3.0 / 2.4, (8.4,)),
    ("postcapillary venule, bed 1 of the cell", 1.0 / 3.0, (9.8, 12.1)),
    ("venule of the intermediate bed", 1.0 / 3.0, (9.8, 12.1)),
    ("collecting venule, deep bed of 0.25 mm2", 1.0 / 3.0 * 0.25 / (2.0 * pitch**2), (12.1, 14.3, 18.8)),
]
for name, share, lumens in cases:
    q = cell_flow * share
    for d in lumens:
        r = 0.5e-3 * d
        g = float(hemo.conductance(np.array([r]), np.array([0.1]), 0.36)[0])   # per 0.1 mm
        drop = q / g / MMHG
        speed = q / (np.pi * r * r)
        out["ties"].append(dict(vessel=name, lumen_um=d, flow_pl_s=round(q * 1e6, 1),
                                mmhg_per_0p1_mm=round(drop, 2), mean_speed_mm_s=round(speed, 2)))
        print(f"{name:58s} {d:5.1f} um  {q * 1e6:6.1f} pL/s  {drop:6.2f} mmHg per 0.1 mm  {speed:5.2f} mm/s")
json.dump(out, open(sys.argv[2], "w"), indent=1)

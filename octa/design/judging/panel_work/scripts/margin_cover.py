"""How far beyond the 3 mm field is each network complete?  Length of vessels per area in
square rings about the field centre, by bed group."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "instrument"))
sys.path.insert(0, str(HERE))
import numpy as np
import interchange as ix
import panel_slabs

DESIGN = HERE.parents[2]
NETS = {
    "mesh2001": DESIGN / "mesh/networks/2001_fovea3", "mesh57": DESIGN / "mesh/networks/57_fovea3",
    "units2001": DESIGN / "units/networks/2001_fovea3mm", "units57": DESIGN / "units/networks/57_fovea3mm",
    "growth2001": DESIGN / "growth/networks/2001_fovea3", "growth57": DESIGN / "growth/networks/57_fovea3",
    "standin2001": DESIGN / "standin/eye2001_3mm", "standin2003": DESIGN / "standin/eye2003_3mm",
}
rings = [(0.9, 1.3), (1.3, 1.5), (1.5, 1.6), (1.6, 1.7), (1.7, 1.8), (1.8, 1.85), (1.85, 1.9), (1.9, 1.95), (1.95, 2.1)]
print("ring (mm, max of |x|, |y|):", rings)
for name, prefix in NETS.items():
    nodes, segments, meta = ix.load(prefix)
    s = panel_slabs.lumen_samples(nodes, segments)
    cheb = np.maximum(np.abs(s["x"]), np.abs(s["y"]))
    for label, pick in (("beds 0,1", np.isin(s["bed"], (0, 1))), ("beds 2,3", np.isin(s["bed"], (2, 3)))):
        row = []
        for lo, hi in rings:
            area = (2 * hi) ** 2 - (2 * lo) ** 2
            row.append(s["length"][pick & (cheb >= lo) & (cheb < hi)].sum() / 1000.0 / area)
        print(f"{name:12s} {label}: " + " ".join(f"{v:6.1f}" for v in row), " mm/mm2; margin in meta:", meta["field"].get("margin"))

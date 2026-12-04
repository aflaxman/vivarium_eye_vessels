"""Free zone beside arteries by the judge's code (m6_free_zone.measure), short print."""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
JUDGE = HERE.parents[2] / "design" / "judging" / "anatomy_code"
sys.path.insert(0, str(JUDGE))
import netlib as nl
import m6_free_zone as m6
prefix = sys.argv[1]
net = nl.load("x", Path(prefix).name, Path(prefix))
out = m6.measure(net, None)
for name, row in out["profiles"].items():
    prof = row.get("profile_mm_per_mm2 (rings of 5 um from -10 um)")
    if prof is None:
        continue
    print(f"{name:20s} mm {row['length_of_these_vessels_mm']:6.1f} plateau {row['plateau_90_to_150um_mm_per_mm2']:5.1f} half-width {row['zone_width_um (profile first reaches half of the plateau)']:5.1f}"
          f" within20 {row['density_within_20um_of_the_wall_over_plateau']:.2f} under {row['density_under_the_lumen_over_plateau']:.2f} | " + " ".join(f"{v:.0f}" for v in prof[:20]))
print("eye free_zone_um", net.meta.get("eye", {}).get("free_zone_um"), [k for k in net.meta.keys()][:20])

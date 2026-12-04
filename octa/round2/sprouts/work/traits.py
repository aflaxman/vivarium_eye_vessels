import numpy as np
from plan import eye_plan
import layers as L
for seed in range(6001, 6009):
    plan = eye_plan(seed)
    e = plan["traits"]
    print(seed, "density", round(e["density"], 3), "per bed", [round(v, 3) for v in e["density_bed"]], "lumen", round(e["lumen_um"], 2), "t_crit", round(e["t_crit"], 1), "free zone", round(e["free_zone_um"], 1), "caliber", round(plan["table"].attrs["anat"]["eye"]["caliber"], 3))

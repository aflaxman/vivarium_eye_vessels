import sys, json
from pathlib import Path
import numpy as np
import measure
from make_network import make
G = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/growth")
for seed in [int(v) for v in sys.argv[1:]]:
    make(seed, (2.0, 0.0), 1.2, str(G / f"work/t{seed}_nasal"), str(G / "cache"), verbose=False)
    net = measure.Net(G / f"work/t{seed}_nasal")
    t = net.meta["bed_traits"]
    row = {measure.BEDS[b]: measure.bed_in_window(net, (2.0, 0.0), 1.0, b) for b in measure.BEDS}
    print(seed, "density trait %.3f lumen %.2f" % (t["density"], t["lumen_um"]))
    for name, r in row.items():
        print("   %-18s L %.1f (per unit trait %.1f)  lumen share %.3f  mean lumen %.2f  loops %d: mean %.0f median %.0f cv %.2f | all vessels of bed %.1f" % (
            name, r["length_mm_per_mm2"], r["length_mm_per_mm2"] / t["density"], r["lumen_area_share"], r["mean_lumen_um"], r["loops"], r["loop_area_mean_um2"], r["loop_area_median_um2"], r["loop_area_cv"], r["all_vessels_of_the_bed_mm_per_mm2"]))

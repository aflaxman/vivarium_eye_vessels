"""Networks of round 1's "units" for the same eyes, from an unchanged copy of its prototype (work/units_proto)."""
import sys, time, json
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/work/units_proto")
import assemble as A
assert "units_proto" in A.__file__, A.__file__
seed = int(sys.argv[1]); side = float(sys.argv[2]); tag = sys.argv[3]
cx = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
cy = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
t0 = time.time()
res = A.make(seed, (cx, cy), side, 0.6, prefix=f"/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/work/units_nets/{seed}_{tag}")
print("units", seed, tag, "seconds", round(time.time() - t0, 2), "segments", len(res["segments"]))
import numpy as np
ring = np.array(res["meta"]["avascular_zone_outline_mm"])
print("ring radius mm: mean", np.hypot(ring[:, 0], ring[:, 1]).mean().round(3), "min", np.hypot(ring[:, 0], ring[:, 1]).min().round(3), "max", np.hypot(ring[:, 0], ring[:, 1]).max().round(3))
print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in res["meta"]["traits"].items() if k in ("t_crit", "pit_width", "density", "lumen_um", "free_zone_um")})

import sys, json
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/work")
import numpy as np
import trace_measure as TM
masks = TM.traced_masks()
rows = {k: TM.measure_mask(m) for k, m in masks.items()}
zone = [k for k, r in rows.items() if r["has_zone"]]
print("regions", len(rows), "with a zone:", len(zone), zone)
s_all = TM.summarise([r for k, r in rows.items() if not r["has_zone"]])
s_zone = TM.summarise([rows[k] for k in zone])
for name, s in (("regions without a zone", s_all), ("regions with a zone", s_zone)):
    print(name)
    for k, v in s.items():
        print(f"   {k:42s} {v['median']:10.3f}  ({v['q1']:.3f} to {v['q3']:.3f}; n {v['n']})")
json.dump({"per_region": rows, "without_zone": s_all, "with_zone": s_zone}, open("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/work/trace_real.json", "w"), indent=1)

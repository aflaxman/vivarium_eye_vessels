"""Graph statistics of the traced regions of the development part (1 to 30)."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, sys.argv[3])
import graphstats as G

D = Path(sys.argv[1]); out = Path(sys.argv[2])
ids = list(range(1, 31))  # development part only; 31 to 55 are a test part and are never read
stats, with_zone, without = [], [], []
zone_dir, vessel_dir, align = [], [], []
for i in ids:
    lab = np.asarray(Image.open(D / "segmented_images" / f"{i}.png").convert("L")) > 0
    st = G.measure_mask(lab, 9.9)
    st["region"] = i
    stats.append(st)
    zd = G.direction_to_zone(st, lab, 9.9)
    (with_zone if zd is not None else without).append(st)
    zone_dir.append(zd)
    vessel_dir.append(G.direction_to_wide_vessels(st, lab, 9.9))
    align.append(G.loop_alignment(st, 9.9))
print("regions with a zone:", [s["region"] for s in with_zone])
res = dict(all=G.summary(stats), plain=G.summary(without), zone=G.summary(with_zone),
           direction_to_zone=G.pool_bands(zone_dir), direction_to_wide_vessels=G.pool_bands(vessel_dir),
           loop_alignment=dict(mean=float(np.nanmean(align)), sd=float(np.nanstd(align))),
           regions_with_zone=[s["region"] for s in with_zone],
           per_region={s["region"]: dict(skeleton=s["skeleton_mm_per_mm2"], fraction=s["vessel_fraction"], order=s["order_whole"], loops=s["loops_per_mm2"]) for s in stats})
out.write_text(json.dumps(res, indent=1))
print(json.dumps({k: res[k] for k in ("direction_to_zone", "direction_to_wide_vessels", "loop_alignment")}, indent=1))
print({k: res["zone"][k] for k in ("skeleton_mm_per_mm2", "loop_area_um2", "loop_elongation_400")})

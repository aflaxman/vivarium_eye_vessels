"""Length per area of the capillaries of each bed at 2 mm nasal (the judge's definition: not a drawn
vessel, lumen below 10 um, by bed label; window 1 x 1 mm at (2, 0)), for the seeds given.
Usage: calibrate_length.py SEEDS [json of fitted overrides]"""
import json, sys
import numpy as np
import assemble as A

seeds = [int(s) for s in sys.argv[1].split(",")]
fitted = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
rows = []
for seed in seeds:
    res = A.make(seed, (2.0, 0.0), 1.0, 0.45, params=dict(fitted=fitted))
    seg, nodes = res["segments"], res["nodes"]
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    length = np.hypot(x[a] - x[b], y[a] - y[b])
    mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    inside = (np.abs(mx - 2.0) < 0.5) & (np.abs(my) < 0.5)
    cap = (seg["role"].to_numpy() != 0) & (2e3 * seg["radius"].to_numpy() < 10.0)
    bed = seg["bed"].to_numpy()
    row = [float(length[inside & cap & (bed == k)].sum()) for k in range(4)]
    tree = float(length[inside & (seg["role"].to_numpy() == 0)].sum())
    lum = 2e3 * seg["radius"].to_numpy()[inside & cap]
    w = length[inside & cap]
    mean = float((lum * w).sum() / w.sum())
    sd = float(np.sqrt((w * (lum - mean) ** 2).sum() / w.sum()))
    rows.append(row + [tree, mean, sd])
    print(seed, " ".join(f"{v:.1f}" for v in row), f"| drawn {tree:.1f} | lumen {mean:.2f} +- {sd:.2f} | {res['meta']['seconds']}")
m = np.mean(rows, axis=0)
print("mean", " ".join(f"{v:.2f}" for v in m), "  targets 21.0 26.9 23.6 21.7")
json.dump(dict(seeds=seeds, columns=["bed0", "bed1", "bed2", "bed3", "drawn", "lumen_mean_um", "lumen_sd_um"], rows=rows, mean=[float(v) for v in m], sd=[float(v) for v in np.std(rows, axis=0)]),
          open("calibration_2mm_nasal.json", "w"), indent=1)

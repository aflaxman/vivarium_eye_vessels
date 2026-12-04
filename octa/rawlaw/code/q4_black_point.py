"""Q4, one hypothesis for `scale_per_um` tested on the volume: the largest value over a slab of static tissue
(avascular core) by the slab's thickness, after a black point is taken off and what falls under it is set to zero,
as a display does. The black point is set on the thinnest slab (20 um) so that a given share of its A-scans is
black. Does the grain (SD over A-scans) of what is shown then grow with the thickness?
    python -I q4_black_point.py VOLDIR MAPS.npz VESSELS.npz OUT.json
"""
import sys, json
import numpy as np
import octlib as o

voldir, maps, vessels, out = sys.argv[1:5]
UM = 1.74
L = lambda n: np.load(f"{voldir}/{n}.npy", mmap_mode="r")
mp = np.load(maps); ilm, ez = mp["ilm"], mp["rpe"]; faz = np.load(vessels)["faz"]
d4v = [L(f"d4_{p}") for p in range(3)]
ys, xs = np.nonzero(faz)
THICK = (20, 40, 60, 80, 100, 120)
vals = {T: {"one pair": [], "mean of 3 pairs": []} for T in THICK}
for y, x in zip(ys, xs):
    z0 = int(ilm[y, x]) + 6
    if z0 + int(round(THICK[-1] / UM)) > ez[y, x] - 5:
        continue
    for T in THICK:
        sl = slice(z0, z0 + int(round(T / UM)))
        a4 = np.stack([(d4v[p][y, x, sl].astype(np.float64) / 255) ** 2 for p in range(3)])
        vals[T]["one pair"].append(a4[0].max()); vals[T]["mean of 3 pairs"].append(a4.mean(axis=0).max())
res = {"a_scans": len(vals[20]["one pair"])}
print("A-scans of the avascular core that hold 120 um:", res["a_scans"])
for kind in ("one pair", "mean of 3 pairs"):
    res[kind] = {}
    base = np.array(vals[20][kind])
    for share in (0.0, 0.2, 0.4, 0.6):
        c = np.quantile(base, share) if share > 0 else 0.0
        row = {}
        for T in THICK:
            v = np.maximum(np.array(vals[T][kind]) - c, 0.0)
            row[T] = {"level": round(float(v.mean()), 4), "grain": round(float(v.std()), 4), "black_share": round(float((v <= 0).mean()), 3)}
        row["grain_at_120_over_grain_at_20"] = round(row[120]["grain"] / row[20]["grain"], 3)
        row["equivalent_scale_per_um"] = round((row[120]["grain"] / row[20]["grain"] - 1) / 100.0, 5)
        res[kind][f"black share {share} at 20 um"] = row
        print(f"  largest of {kind}, black point at the {share:.1f} quantile of the 20 um slab ({c:.3f}): " + "; ".join(f"{T} um {row[T]['level']:.3f} +- {row[T]['grain']:.3f} (black {row[T]['black_share']:.2f})" for T in THICK) +
              f"  -> grain 120 um over 20 um: {row['grain_at_120_over_grain_at_20']}, per um {row['equivalent_scale_per_um']}")
json.dump(res, open(out, "w"), indent=1)

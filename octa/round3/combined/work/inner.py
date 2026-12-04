"""inner.py PREFIX : where each bed begins outside the declared outline of the zone: by direction (36 sectors), the innermost vessel of a bed's label
less the outline's radius (um); median and quartiles over the sectors"""
import sys, json, numpy as np, pandas as pd
prefix = sys.argv[1]
nodes = pd.read_parquet(prefix + "_nodes.parquet"); seg = pd.read_parquet(prefix + "_segments.parquet"); meta = json.load(open(prefix + ".json"))
out = np.array(meta["avascular_zone_outline_mm"], float) if "avascular_zone_outline_mm" in meta else None
x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
a, b, bed, role = (seg[k].to_numpy() for k in ("a", "b", "bed", "role"))
ang_o = np.arctan2(out[:, 1], out[:, 0]); order = np.argsort(ang_o); ro = np.hypot(out[:, 0], out[:, 1])[order]; ang_o = ang_o[order]
mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
r, th = np.hypot(mx, my), np.arctan2(my, mx)
outside = 1e3 * (r - np.interp(th, ang_o, ro, period=2 * np.pi))
sector = np.floor((th + np.pi) / (2 * np.pi) * 36).astype(int) % 36
for k, name in ((1, "superficial"), (2, "intermediate"), (3, "deep"), (4, "between beds")):
    m = (bed == k) & (role != 0) & (r < 1.2)
    inner = np.array([outside[m & (sector == s)].min() if (m & (sector == s)).any() else np.nan for s in range(36)])
    dens = [round(float(np.hypot(x[a] - x[b], y[a] - y[b])[m & (outside >= lo) & (outside < hi)].sum() / max(1e-9, np.pi * 1e-6 * ((np.mean(ro) * 1e3 + hi) ** 2 - (np.mean(ro) * 1e3 + lo) ** 2))), 1) for lo, hi in ((0, 50), (50, 100), (100, 150), (150, 200), (200, 300), (300, 500))]
    print(f"{name:13s} innermost vessel outside the outline, um: least {np.nanmin(inner):6.1f} quartiles {np.nanpercentile(inner, 25):6.1f} {np.nanmedian(inner):6.1f} {np.nanpercentile(inner, 75):6.1f} most {np.nanmax(inner):6.1f} | mm/mm2 in bands 0-50/50-100/100-150/150-200/200-300/300-500 um outside: {dens}")

import sys, pickle
sys.path.insert(0, "/dev/shm/look2/src_p")
import numpy as np
from scipy.interpolate import RegularGridInterpolator
for f in sys.argv[1:]:
    n, s, about, g = pickle.load(open(f, "rb")); x, y, z = (n[k].to_numpy() for k in ("x", "y", "depth")); a, b = s["a"].to_numpy(), s["b"].to_numpy(); role, bed = s["role"].to_numpy(), s["bed"].to_numpy(); gx, gy = np.asarray(g["x"]), np.asarray(g["y"]); at = lambda name: RegularGridInterpolator((gy, gx) if np.asarray(g[name]).shape == (len(gy), len(gx)) else (gx, gy), 1000 * np.asarray(g[name]))
    mx, my, mz = (x[a] + x[b]) / 2, (y[a] + y[b]) / 2, 1000 * (z[a] + z[b]) / 2; r = np.hypot(mx, my); q = lambda name, k: at(name)(np.column_stack([my[k], mx[k]])) - at("z_ilm")(np.column_stack([my[k], mx[k]]))
    k = role == 8; ipl = q("z_ipl_inl", k); print(f.split("/")[-1], "ring: r", np.round(np.percentile(r[k], (0, 50, 100)), 2), "depth um", np.round(np.percentile(mz[k], (0, 25, 50, 75, 100)), 0), "IPL/INL", np.round(np.percentile(ipl, (0, 25, 50, 75, 100)), 0), "share above IPL/INL-18:", round(float((mz[k] < ipl - 18).mean()), 2), "| RPE", np.round(np.median(q("z_rpe", k)), 0), "70% rule", np.round(np.median(.7 * (q("z_rpe", k) - 110)), 0))
    for name, m in (("superficial capillaries", (role == 7) & (bed == 1)), ("intermediate", (role == 7) & (bed == 2)), ("deep", (role == 7) & (bed == 3)), ("side trees", np.isin(role, (2, 3)) & (bed == 1))):
        row = []
        rim = np.median(r[k])
        for lo, hi in ((-.05, .05), (.05, .1), (.1, .2), (.2, .4), (.4, .8)):
            o = m & (r - rim > lo) & (r - rim < hi)
            if o.sum() < 5: row.append("      -      "); continue
            i = q("z_ipl_inl", o); row.append(f"{np.median(mz[o]):4.0f}/{np.median(i):4.0f} {float((mz[o] < i - 18).mean()):4.2f}")
        print(f"   {name:24s} depth/IPL-INL, share in the slab, by distance from the ring -.05 .05 .1 .2 .4 .8: ", " | ".join(row))
